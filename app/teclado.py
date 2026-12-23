#!/usr/bin/python3
# SPDX-License-Identifier: GPL-2.0-only
"""Controle local de iluminação do Avell STORM 350."""

from pathlib import Path
import colorsys, os, re, subprocess, threading, sys

sys.path.insert(0, str(Path(__file__).resolve().parent))
from compat import NODE, HELPER, problems
import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gtk, Gdk, GLib, Gio

COLORS = [
    "#FF405C",
    "#FF872C",
    "#FFCE42",
    "#68F68B",
    "#20E1CD",
    "#39BFFF",
    "#486AFF",
    "#9759FF",
    "#F350CC",
    "#FFFFFF",
]
NAMES = [
    "Vermelho",
    "Laranja",
    "Amarelo",
    "Verde",
    "Turquesa",
    "Azul claro",
    "Azul",
    "Violeta",
    "Rosa",
    "Branco",
]
STYLE = b"""
window, headerbar {background:#151924; color:#f2f6ff; border:0; box-shadow:none;}
label {color:#eaf0ff;} label.muted {color:#b5bdd4; font-size:13px;}
label.section {font-size:12px; color:#9daecc; font-weight:bold; letter-spacing:1px;}
button, entry, combobox button {background:#272f41; border:1px solid #39455b; border-radius:9px; box-shadow:none; color:#f5f6ff; text-shadow:none; padding:8px 12px;}
button:hover {background:#394762;} button.primary {background:#6c57dc; border-color:#8672f4; font-weight:bold;}
button.primary:hover {background:#826ef5;} button:disabled {opacity:0.48;}
button.swatch {min-width:24px;min-height:24px; padding:3px; border-radius:18px;}
button.swatch:hover {border-color:white;} scale trough {background:#46526c;} scale highlight {background:#9378ff;}
"""


def color(text):
    if not re.fullmatch("#[a-fA-F0-9]{6}", text):
        raise ValueError("Use uma cor como #22AAFF.")
    return tuple(int(text[i : i + 2], 16) for i in (1, 3, 5))


def hexcolor(rgb):
    return "#%02X%02X%02X" % tuple(rgb)


def channel(rgb):
    return tuple(round(i * 50 / 255) for i in rgb)


def initial():
    state = tuple(map(int, NODE.read_text().split()))
    if (
        len(state) != 4
        or not all(0 <= v <= 50 for v in state[:3])
        or not 0 <= state[3] <= 4
    ):
        raise ValueError("Resposta inválida do controlador.")
    return state


def write(rgb, level):
    vals = channel(rgb)
    if not any(vals):
        raise ValueError("Para apagar o teclado, use o botão Apagar.")
    if level not in (-1, 0, 1, 2, 3, 4):
        raise ValueError("Brilho inválido.")
    NODE.write_text("%d %d %d %d\n" % (*vals, level))
    actual = initial()
    if actual[:3] != vals or (level != -1 and actual[3] != level):
        raise OSError("O teclado não confirmou o valor. Efeito interrompido.")
    return actual


def temp():
    for f in Path("/sys/class/hwmon").glob("hwmon*/name"):
        if f.read_text().strip() == "coretemp":
            val = int(f.with_name("temp1_input").read_text()) / 1000
            if 0 <= val <= 115:
                return val
    raise ValueError("Sensor da CPU indisponível.")


FIXED, CYCLE, TEMPERATURE, RAINBOW, GRADIENT, BREATH = range(6)
SMOOTH = (RAINBOW, GRADIENT, BREATH)
INTERVAL_MS = (1500, 1000, 500)


def dynamic(mode, base, index, target=None):
    if mode in (GRADIENT, BREATH):
        # Percurso de ida e volta. A inversão mantém os dois extremos exatos.
        steps = 40 if mode == GRADIENT else 20
        position = steps - abs(index % (2 * steps) - steps)
        if mode == BREATH:
            target = tuple(round(v * 0.15) for v in base)
        rgb = tuple(round(a + (b - a) * position / steps) for a, b in zip(base, target))
        # Uma cor quase preta pode arredondar os três canais para zero.
        if not any(channel(rgb)):
            strongest = max(range(3), key=rgb.__getitem__)
            return tuple(5 if i == strongest else 0 for i in range(3))
        return rgb
    if mode in (CYCLE, RAINBOW):
        steps = 120 if mode == RAINBOW else 12
        h, s, v = colorsys.rgb_to_hsv(*(i / 255 for i in base))
        return tuple(
            round(i * 255)
            for i in colorsys.hsv_to_rgb(
                (h + (index % steps) / steps) % 1, max(0.9, s), max(0.7, v)
            )
        )
    t = temp()
    return color(
        "#28B5FF"
        if t < 60
        else "#30E799" if t < 75 else "#FFB832" if t < 88 else "#FF384D"
    )


def draw_gradient(widget, cr, app):
    import cairo

    width = widget.get_allocated_width()
    height = widget.get_allocated_height()
    try:
        start = color(app.entry.get_text())
        end = color(app.end_entry.get_text())
    except ValueError:
        return
    gradient = cairo.LinearGradient(0, 0, width, 0)
    for pos, rgb in enumerate((start, end)):
        gradient.add_color_stop_rgb(pos, *(v / 255 for v in rgb))
    rounded(cr, 0, (height - 12) / 2, width, 12, 6)
    cr.set_source(gradient)
    cr.fill()


def rounded(cr, x, y, w, h, r):
    from math import pi

    cr.new_sub_path()
    for i, (a, b) in enumerate(
        ((x + w - r, y + r), (x + w - r, y + h - r), (x + r, y + h - r), (x + r, y + r))
    ):
        cr.arc(a, b, r, (i - 1) * pi / 2, i * pi / 2)
    cr.close_path()


def draw(widget, cr, app):
    width = widget.get_allocated_width()
    rgb = app.preview
    intensity = app.light.get_value() / 4 if app.lit else 0
    tint = [v / 255 * intensity for v in rgb]
    cr.set_source_rgb(0.055, 0.068, 0.103)
    rounded(cr, 0, 0, width, 154, 16)
    cr.fill()
    cr.translate((width - 456) / 2, 12)
    for row, units in enumerate(
        (
            [1] * 16,
            [1] * 13 + [2, 1],
            [1.5] + [1] * 11 + [2.5, 1],
            [2] + [1] * 10 + [3, 1],
            [2.5] + [1] * 10 + [1.5, 1, 1],
            [1.5, 1, 1, 1, 5, 1, 1, 1.5, 1, 1, 1],
        )
    ):
        x = 0
        for unitsize in units:
            w = 28.5 * unitsize - 4
            y = 22 * row
            if row == 0:
                y += 1
            rounded(cr, x, y, w, 17, 4)
            cr.set_source_rgb(*[0.17 + 0.65 * v for v in tint])
            cr.fill()
            rounded(cr, x + 1.1, y + 1.1, w - 2.2, 14, 3)
            cr.set_source_rgb(0.105, 0.124, 0.18)
            cr.fill()
            cr.set_source_rgb(*[0.26 + 0.72 * v for v in tint])
            mark = 6 if unitsize < 5 else 30
            rounded(cr, x + (w - mark) / 2, y + 6, mark, 2.5, 1)
            cr.fill()
            x += 28.5 * unitsize


def button(title, func, style=None):
    b = Gtk.Button(label=title)
    b.connect("clicked", func)
    if style:
        b.get_style_context().add_class(style)
    return b


def label(txt, style="muted"):
    l = Gtk.Label(label=txt, xalign=0)
    l.get_style_context().add_class(style)
    return l


def row(*children):
    h = Gtk.Box(spacing=8)
    for child in children:
        h.pack_start(child, True, True, 0)
    return h


def combo(values):
    c = Gtk.ComboBoxText()
    for v in values:
        c.append_text(v)
    c.set_active(0)
    return c


class Panel(Gtk.Application):
    def __init__(self, demo=False, testing=False):
        appid = "br.local.Avell.Teclado" + (".Demo" if demo else "")
        flags = (
            Gio.ApplicationFlags.NON_UNIQUE
            if testing
            else Gio.ApplicationFlags.FLAGS_NONE
        )
        super().__init__(application_id=appid, flags=flags)
        self.demo = demo
        self.blocked = [] if demo else problems()
        self.win = None
        self.timer = 0
        self.busy = False
        self.connected = False
        self.lit = True
        self.preview = color("#39BFFF")
        self.after_write = None
        self.last = None
        self.original = None

    def do_activate(self):
        if self.win:
            self.win.present()
            return
        css = Gtk.CssProvider()
        css.load_from_data(STYLE)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), css, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )
        self.win = Gtk.ApplicationWindow(
            application=self, title="Teclado RGB", resizable=False
        )
        self.win.set_icon_from_file(str(Path(__file__).with_name("teclado.svg")))
        self.win.connect("delete-event", self.close)
        bar = Gtk.HeaderBar(
            title="Teclado RGB",
            subtitle=(
                "Demonstração  •  Sem acessar o teclado"
                if self.demo
                else "Avell  •  STORM 350"
            ),
            show_close_button=True,
        )
        self.win.set_titlebar(bar)
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10, margin=20)
        box.set_size_request(500, -1)
        self.win.add(box)
        self.art = Gtk.DrawingArea()
        self.art.set_size_request(500, 154)
        self.art.connect("draw", draw, self)
        box.add(self.art)
        self.color_label = label("COR DO TECLADO", "section")
        box.add(self.color_label)
        colors = Gtk.Box(spacing=8, homogeneous=True)
        for text, name in zip(COLORS, NAMES):
            sw = button("", lambda b, s=text: self.choose(s), "swatch")
            sw.set_tooltip_text(name)
            sw.get_accessible().set_name(name)
            style = Gtk.CssProvider()
            style.load_from_data(("button {background:" + text + ";}").encode())
            sw.get_style_context().add_provider(style, 800)
            colors.add(sw)
        box.add(colors)
        self.entry = Gtk.Entry(
            text=hexcolor(self.preview), max_length=7, width_chars=10
        )
        self.entry.connect("changed", self.edit)
        box.add(
            row(
                self.entry,
                button("Escolher outra cor…", lambda b: self.picker(self.entry)),
            )
        )
        self.end_entry = Gtk.Entry(text="#F350CC", max_length=7, width_chars=9)
        self.end_entry.get_accessible().set_name("Segunda cor do degradê")
        self.end_entry.connect("changed", self.edit)
        self.strip = Gtk.DrawingArea()
        self.strip.set_size_request(96, 16)
        self.end_row = row(
            self.strip,
            self.end_entry,
            button("Segunda cor…", lambda b: self.picker(self.end_entry)),
        )
        self.strip.connect("draw", draw_gradient, self)
        self.end_row.show_all()
        self.end_row.set_no_show_all(True)
        self.end_row.hide()
        box.add(self.end_row)
        box.add(label("BRILHO", "section"))
        self.light = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 1, 4, 1)
        self.light.set_value(3)
        self.light.set_digits(0)
        self.light.set_hexpand(True)
        self.light.set_value_pos(Gtk.PositionType.RIGHT)
        self.light.connect("value-changed", self.adjust)
        box.add(self.light)
        box.add(label("MODO", "section"))
        self.mode = combo(
            [
                "Cor fixa",
                "Ciclo de cores",
                "Temperatura da CPU",
                "Arco-íris suave",
                "Degradê personalizado",
                "Respiração",
            ]
        )
        self.speed = combo(
            ["A cada 5 segundos", "A cada 15 segundos", "A cada 30 segundos"]
        )
        self.speed.set_active(1)
        self.speed.set_sensitive(False)
        self.pace = combo(["Lenta", "Média", "Rápida"])
        self.pace.set_active(1)
        self.pace.get_accessible().set_name("Velocidade da transição")
        self.pace.connect("changed", self.adjust)
        self.timing = Gtk.Stack()
        self.timing.add_named(self.speed, "interval")
        self.timing.add_named(self.pace, "pace")
        self.mode.connect("changed", self.adjust)
        self.speed.connect("changed", self.adjust)
        box.add(row(self.mode, self.timing))
        self.note = label("")
        self.note.set_line_wrap(True)
        self.note.set_max_width_chars(58)
        self.note.set_size_request(490, 40)
        box.add(self.note)
        self.applybtn = button("Aplicar", self.apply, "primary")
        self.offbtn = button("Apagar", self.off)
        self.resetbtn = button("Restaurar", self.reset)
        self.controls = row(self.resetbtn, self.offbtn, self.applybtn)
        box.add(self.controls)
        if not getattr(self, "hide_for_test", False):
            self.win.show_all()
        self.load()

    def load(self):
        self.connected = False
        if self.blocked:
            self.note.set_text(
                self.blocked[0] + " Use avell-storm-rgb --demo para simular."
            )
        elif self.demo or (NODE.exists() and os.access(NODE, os.W_OK)):

            try:
                self.original = (11, 37, 50, 3) if self.demo else initial()
                self.last = self.original
                self.connected = True
                self.light.set_value(max(1, self.original[3]))
                if any(self.original[:3]):
                    self.choose(
                        hexcolor(round(v * 255 / 50) for v in self.original[:3])
                    )
                self.lit = self.original[3] > 0
                self.note.set_text(
                    "Demonstração local. Clique em Simular para visualizar os efeitos."
                    if self.demo
                    else "Controlador conectado. Selecione cor, brilho e modo e clique em Aplicar."
                )
            except Exception as e:
                self.note.set_text(str(e))
        else:
            self.note.set_text(
                "Prévia local. Ative o controle do teclado para aplicar as cores."
            )
        self.refresh()

    def refresh(self):
        self.applybtn.set_label(
            "Simular"
            if self.demo
            else ("Aplicar" if self.connected else "Ativar controle…")
        )
        self.applybtn.set_sensitive(not self.blocked)
        self.controls.set_sensitive(not self.busy)
        self.entry.set_sensitive(not self.busy)
        self.end_row.set_sensitive(not self.busy)
        self.offbtn.set_sensitive(self.connected)
        self.resetbtn.set_sensitive(
            self.connected and self.original is not None and any(self.original[:3])
        )
        self.art.queue_draw()

    def stop(self):
        if self.timer:
            GLib.source_remove(self.timer)
            self.timer = 0

    def adjust(self, *args):
        self.stop()
        self.lit = True
        kind = self.mode.get_active()
        self.speed.set_sensitive(kind != FIXED)
        self.timing.set_visible_child_name("pace" if kind in SMOOTH else "interval")
        self.end_row.set_visible(kind == GRADIENT)
        self.color_label.set_text(
            "PRIMEIRA COR" if kind == GRADIENT else "COR DO TECLADO"
        )
        self.strip.queue_draw()
        self.art.queue_draw()
        if self.blocked:
            self.note.set_text(
                self.blocked[0] + " Use avell-storm-rgb --demo para simular."
            )
        elif self.demo:
            self.note.set_text(
                "Demonstração. Clique em Simular para visualizar os ajustes."
            )
        else:
            self.note.set_text(
                "Prévia. Clique em Aplicar para usar o ajuste."
                if self.connected
                else "Prévia local. O teclado permanece inalterado."
            )

    def edit(self, entry):
        self.adjust()
        try:
            self.preview = color(entry.get_text())
        except ValueError:
            self.note.set_text("Informe uma cor hexadecimal, por exemplo #22AAFF.")
        self.art.queue_draw()

    def choose(self, text):
        self.entry.set_text(text)
        self.edit(self.entry)

    def picker(self, entry):
        dlg = Gtk.ColorChooserDialog(title="Escolha uma cor", transient_for=self.win)
        dlg.set_use_alpha(False)
        rgba = Gdk.RGBA()
        if not rgba.parse(entry.get_text()):
            rgba.parse(hexcolor(self.preview))
        dlg.set_rgba(rgba)
        if dlg.run() == Gtk.ResponseType.OK:
            v = dlg.get_rgba()
            entry.set_text(hexcolor(round(i * 255) for i in (v.red, v.green, v.blue)))
        dlg.destroy()

    def apply(self, *args):
        if self.blocked or self.defer(self.apply):
            return
        self.stop()
        if not self.connected:
            self.activate_driver()
            return
        try:
            self.base = color(self.entry.get_text())
            if not any(channel(self.base)):
                raise ValueError("Cor abaixo do mínimo. Use Apagar para desligar.")
            self.kind = self.mode.get_active()
            self.target = None
            if self.kind == GRADIENT:
                self.target = color(self.end_entry.get_text())
                if not any(channel(self.target)):
                    raise ValueError("A segunda cor está abaixo do mínimo do teclado.")
                if channel(self.target) == channel(self.base):
                    raise ValueError("Escolha duas cores diferentes para o degradê.")
            self.index = 0
            self.send(
                (
                    dynamic(self.kind, self.base, 0, self.target)
                    if self.kind
                    else self.base
                ),
                int(self.light.get_value()),
            )
            if self.kind in SMOOTH:
                self.timer = GLib.timeout_add(
                    INTERVAL_MS[self.pace.get_active()], self.tick
                )
            elif self.kind:
                self.timer = GLib.timeout_add_seconds(
                    (5, 15, 30)[self.speed.get_active()], self.tick
                )
        except Exception as e:
            self.note.set_text(str(e))

    def tick(self):
        if self.busy:
            return True
        try:
            self.index += 1
            next_color = dynamic(self.kind, self.base, self.index, self.target)
            if self.last[:3] != channel(next_color):
                self.send(next_color, -1)
            return True
        except Exception as e:
            self.timer = 0
            self.note.set_text(str(e))
            return False

    def defer(self, action):
        # Um clique no meio de uma transição deve aguardar a confirmação do teclado.
        if self.busy and self.connected:
            self.stop()
            self.after_write = action
        return self.busy

    def off(self, *args):
        if self.defer(self.off):
            return
        self.stop()
        self.send(
            (
                tuple(round(i * 255 / 50) for i in self.last[:3])
                if self.last and any(self.last[:3])
                else color("#FFFFFF")
            ),
            0,
        )

    def reset(self, *args):
        if self.defer(self.reset):
            return
        self.stop()
        self.mode.set_active(0)
        self.light.set_value(max(1, self.original[3]))
        self.choose(hexcolor(round(i * 255 / 50) for i in self.original[:3]))
        self.send(self.preview, self.original[3])

    def send(self, rgb, level):
        if not self.connected or self.blocked or self.busy:
            return
        self.busy = True
        if self.demo:
            GLib.idle_add(
                self.finish,
                (*channel(rgb), self.last[3] if level == -1 else level),
                rgb,
                None,
            )
            return
        if level != -1:
            self.refresh()

        def job():
            try:
                GLib.idle_add(self.finish, write(rgb, level), rgb, None)
            except Exception as e:
                GLib.idle_add(self.finish, None, rgb, str(e))

        threading.Thread(target=job, daemon=True).start()

    def finish(self, actual, rgb, error):
        self.busy = False
        if error:
            self.stop()
            self.note.set_text(error)
        else:
            self.last = actual
            self.lit = actual[3] > 0
            self.preview = rgb
            if self.timer and not self.lit:
                self.stop()
            self.note.set_text(
                "Modo dinâmico ativo. Minimize para continuar ou feche para parar."
                if self.timer
                else (
                    ("Simulação • " if self.demo else "Cor aplicada • ") + hexcolor(rgb)
                    if self.lit
                    else "Iluminação apagada."
                )
            )
        self.refresh()
        action, self.after_write = self.after_write, None
        if action and (not error or action == self.win.close):
            action()
        return False

    def activate_driver(self):
        if self.demo or self.blocked:
            return
        if not HELPER.is_file():
            self.note.set_text("Instale o pacote avell-storm-rgb para ativar o módulo.")
            return
        question = Gtk.MessageDialog(
            transient_for=self.win,
            modal=True,
            message_type=Gtk.MessageType.WARNING,
            buttons=Gtk.ButtonsType.CANCEL,
            text="Ativar o driver experimental de RGB?",
        )
        question.format_secondary_text(
            "Salve seu trabalho. Este módulo local não assinado pode causar instabilidade. A ativação vale até a próxima reinicialização."
        )
        question.add_button("Ativar", Gtk.ResponseType.OK)
        question.set_default_response(Gtk.ResponseType.CANCEL)
        response = question.run()
        question.destroy()
        if response != Gtk.ResponseType.OK:
            return
        self.pending = (self.entry.get_text(), self.light.get_value())
        self.busy = True
        self.refresh()

        def job():
            try:
                rc = subprocess.run(["/usr/bin/pkexec", str(HELPER)]).returncode
            except OSError:
                rc = 127
            GLib.idle_add(self.loaded, rc)

        threading.Thread(target=job, daemon=True).start()

    def loaded(self, rc):
        self.busy = False
        self.load()
        if self.connected:
            self.light.set_value(self.pending[1])
            self.choose(self.pending[0])
            self.note.set_text(
                "Controle ativado. Clique em Aplicar para enviar a cor escolhida."
            )
        elif rc in (126, 127):
            self.note.set_text(
                "Autenticação cancelada ou indisponível. A prévia continua disponível."
            )
        elif rc:
            self.note.set_text(
                "Ativação recusada. Confira a compatibilidade com avell-storm-rgb --verificar."
            )
        return False

    def close(self, *args):
        if self.defer(self.win.close):
            return True
        self.stop()
        return False


if __name__ == "__main__":
    if os.geteuid() == 0:
        sys.exit("Abra a interface com seu usuário normal.")
    sys.exit(Panel(demo="--demo" in sys.argv[1:]).run([sys.argv[0]]))
