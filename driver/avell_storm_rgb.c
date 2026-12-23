// SPDX-License-Identifier: GPL-2.0
/*
 * Local keyboard-only interface for Avell STORM 350 NB003810, BIOS N.1.04Ave01.
 * Register semantics: Linux drivers/platform/x86/uniwill/uniwill-acpi.c
 * and TUXEDO tuxedo-drivers src/uniwill_leds.h. No global EC controls.
 * No firmware writes when binding, unbinding, suspending or reading.
 */
#include <linux/acpi.h>
#include <linux/delay.h>
#include <linux/dmi.h>
#include <linux/module.h>
#include <linux/mutex.h>
#include <linux/platform_device.h>

#define MODEL "avell_storm_rgb"
#define FEATURES 0x766
#define RGB_CAP BIT(2)
#define TRIGGER 0x767
#define APPLY_RGB BIT(5)
#define RED 0x769
#define GREEN 0x76a
#define BLUE 0x76b
#define BRIGHT 0x78c
#define APPLY_LEVEL BIT(4)
#define LIMIT 50

static DEFINE_MUTEX(rgb_lock);
static int read_byte(struct device *dev, u16 addr, u8 *value)
{
    union acpi_object arg = { .integer = { .type = ACPI_TYPE_INTEGER, .value = addr } };
    struct acpi_object_list params = { 1, &arg };
    unsigned long long result;
    acpi_status st = acpi_evaluate_integer(ACPI_HANDLE(dev), "ECRR", &params, &result);

    usleep_range(6000, 12000);
    if (ACPI_FAILURE(st) || result > U8_MAX)
        return -EIO;
    *value = result;
    return 0;
}

static int write_byte(struct device *dev, u16 addr, u8 value)
{
    union acpi_object args[2] = {
        { .integer = { .type = ACPI_TYPE_INTEGER, .value = addr } },
        { .integer = { .type = ACPI_TYPE_INTEGER, .value = value } },
    };
    struct acpi_object_list params = { 2, args };
    acpi_status st;

    if (addr != RED && addr != GREEN && addr != BLUE && addr != TRIGGER && addr != BRIGHT)
        return -EINVAL;
    st = acpi_evaluate_object(ACPI_HANDLE(dev), "ECRW", &params, NULL);
    usleep_range(6000, 12000);
    return ACPI_SUCCESS(st) ? 0 : -EIO;
}

static int read_state(struct device *dev, u8 *v)
{
    u8 features;
    if (read_byte(dev, FEATURES, &features))
        return -EIO;
    if (!(features & RGB_CAP)) {
        dev_warn_ratelimited(dev,"RGB capability absent (0x%02x)\n",features);
        return -ENODEV;
    }
    if (read_byte(dev, RED, &v[0]) || read_byte(dev, GREEN, &v[1]) ||
        read_byte(dev, BLUE, &v[2]) || read_byte(dev, BRIGHT, &v[3]))
        return -EIO;
    if (v[0] > LIMIT || v[1] > LIMIT || v[2] > LIMIT || (v[3] >> 5) > 4) {
        dev_warn_ratelimited(dev,"Unexpected keyboard range (%u,%u,%u,0x%02x)\n",v[0],v[1],v[2],v[3]);
        return -ERANGE;
    }
    return 0;
}

static ssize_t avell_rgb_show(struct device *dev, struct device_attribute *attr, char *buf)
{
    u8 v[4];
    int ret;
    guard(mutex)(&rgb_lock);
    ret = read_state(dev,v);
    if (ret) return ret;
    return sysfs_emit(buf,"%u %u %u %u\n",v[0],v[1],v[2],v[3] >> 5);
}

/* A single bounded transaction. Level -1 preserves a change made by the Fn keys. */
static ssize_t avell_rgb_store(struct device *dev, struct device_attribute *attr,
                               const char *buf, size_t count)
{
    int r,g,b,level,ret;
    char extra;
    u8 v[4],trigger,desired[3];
    bool changed;
    if (count>16 || sscanf(buf,"%d %d %d %d %c",&r,&g,&b,&level,&extra)!=4 ||
        r<0 || r>LIMIT || g<0 || g>LIMIT || b<0 || b>LIMIT ||
        level < -1 || level>4 || !(r|g|b))
        return -EINVAL;
    desired[0]=r; desired[1]=g; desired[2]=b;
    guard(mutex)(&rgb_lock);
    ret=read_state(dev,v);
    if (ret) return ret;
    changed=memcmp(v,desired,3)!=0;
    if (changed) {
        for (int i=0; i<3; i++) {
            if (v[i]!=desired[i] && write_byte(dev,RED+i,desired[i]))
                return -EIO;
        }
        if (read_byte(dev,TRIGGER,&trigger) ||
            write_byte(dev,TRIGGER,trigger|APPLY_RGB))
            return -EIO;
    }
    if (level>=0 && (changed || (v[3]>>5)!=level)) {
        u8 status;
        if (read_byte(dev,BRIGHT,&status) ||
            write_byte(dev,BRIGHT,(status&0x0f)|APPLY_LEVEL|(level<<5)))
            return -EIO;
    }
    return count;
}
static DEVICE_ATTR_RW(avell_rgb);
static struct attribute *avell_attrs[] = { &dev_attr_avell_rgb.attr, NULL };
ATTRIBUTE_GROUPS(avell);

static int avell_probe(struct platform_device *pdev)
{
    struct device *dev=&pdev->dev;
    u8 v[4];
    if (!dmi_match(DMI_SYS_VENDOR, "Avell") || !dmi_match(DMI_BOARD_NAME,"STORM 350") ||
        !dmi_match(DMI_PRODUCT_SKU,"NB003810") || !dmi_match(DMI_BIOS_VERSION,"N.1.04Ave01") ||
        !ACPI_HANDLE(dev) || !acpi_has_method(ACPI_HANDLE(dev),"ECRR") ||
        !acpi_has_method(ACPI_HANDLE(dev),"ECRW"))
        return -ENODEV;
    return read_state(dev,v);
}
static const struct acpi_device_id ids[] = { { "INOU0000" }, {} };
static struct platform_driver avell_driver = {
    .probe=avell_probe,
    .driver={
        .name=MODEL, .acpi_match_table=ids, .dev_groups=avell_groups,
    },
};
module_platform_driver(avell_driver);
MODULE_LICENSE("GPL");
MODULE_DESCRIPTION("Avell STORM 350 NB003810 keyboard RGB only");
