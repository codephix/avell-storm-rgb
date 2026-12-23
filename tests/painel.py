from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch
import time
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "app"))
import teclado as k
from gi.repository import GLib, Gtk


def pump(secs=0.1):
    end = time.monotonic() + secs
    while time.monotonic() < end:
        while Gtk.events_pending():
            Gtk.main_iteration_do(False)
        time.sleep(0.005)


def transitions():
    red, blue = (255, 0, 0), (0, 0, 255)
    for mode, steps in ((k.GRADIENT, 80), (k.RAINBOW, 120), (k.BREATH, 40)):
        frames = [k.dynamic(mode, red, i, blue) for i in range(steps + 1)]
        assert frames[0] == frames[-1] == red
        values = [k.channel(rgb) for rgb in frames]
        assert all(any(v) and all(0 <= n <= 50 for n in v) for v in values)
        for prev, cur in zip(values, values[1:]):
            assert max(abs(a - b) for a, b in zip(prev, cur)) <= 3
        if mode == k.RAINBOW:
            assert len(set(values)) == steps
        else:
            assert values == values[::-1]
            assert values[steps // 2] == (
                (0, 0, 50) if mode == k.GRADIENT else (7, 0, 0)
            )
        for i in range(steps):
            assert any(k.channel(k.dynamic(mode, (3, 0, 0), i, (0, 0, 3))))
    print("Ciclos completos, extremos, suavidade e limites OK")


def run():
    with TemporaryDirectory() as d:
        k.NODE = Path(d) / "mock"
        state = [(0, 0, 50, 2)]
        k.NODE.write_text("0 0 50 2\n")

        def write(rgb, val):
            st = (*k.channel(rgb), state[-1][3] if val == -1 else val)
            state.append(st)
            k.NODE.write_text("%d %d %d %d\n" % st)
            return st

        with patch.object(k, "problems", return_value=[]):
            panel = k.Panel(testing=True)
        panel.hide_for_test = True
        panel.register(None)
        panel.activate()
        pump()
        assert len(state) == 1 and panel.original == (0, 0, 50, 2)
        with patch.object(k, "write", write):
            panel.choose("#FF0000")
            panel.light.set_value(4)
            panel.apply()
            pump()
            assert state[-1] == (50, 0, 0, 4)
            panel.mode.set_active(1)
            panel.apply()
            pump()
            panel.tick()
            pump()
            assert state[-1] != (50, 0, 0, 4) and panel.timer
            panel.off()
            pump()
            assert not panel.timer and state[-1][3] == 0
            panel.reset()
            pump()
            assert state[-1] == (0, 0, 50, 2)
            panel.mode.set_active(2)
            with patch.object(k, "temp", return_value=90):
                panel.apply()
                pump()
                assert state[-1][:3] == k.channel(k.color("#FF384D"))
            panel.mode.set_active(k.GRADIENT)
            panel.choose("#FF0000")
            panel.end_entry.set_text("#0000FF")
            panel.apply()
            pump()
            assert panel.timer and state[-1] == (50, 0, 0, 2)
            panel.tick()
            pump()
            assert state[-1] == (49, 0, 1, 2)
            panel.tick()
            panel.off()  # a escrita anterior ainda está sendo confirmada
            pump()
            assert state[-1][3] == 0 and not panel.timer and not panel.busy
            panel.mode.set_active(k.RAINBOW)
            panel.apply()
            pump()
            with patch.object(k, "write", side_effect=OSError("Falha simulada")):
                panel.tick()
                pump()
                assert not panel.timer and panel.note.get_text() == "Falha simulada"
            panel.win.destroy()
        print("Prévia, seletor, restauração, desligamento, ciclo e temperatura OK")
        assert k.write((255, 0, 0), 1) == (50, 0, 0, 1)
        try:
            k.write((0, 0, 0), 3)
        except ValueError:
            pass
        else:
            raise AssertionError()
        assert all(k.channel((round(i * 255 / 50), 0, 0))[0] == i for i in range(51))


def simulate():
    with patch.object(
        k, "initial", side_effect=AssertionError("leitura real")
    ), patch.object(
        k, "write", side_effect=AssertionError("escrita real")
    ), patch.object(
        k, "problems", side_effect=AssertionError("leitura DMI")
    ):
        demo = k.Panel(demo=True, testing=True)
        demo.hide_for_test = True
        demo.register(None)
        demo.activate()
        pump()
        demo.choose("#FF0000")
        demo.apply()
        pump()
        assert demo.last == (50, 0, 0, 3) and not demo.busy
        demo.mode.set_active(k.GRADIENT)
        assert demo.end_row.get_visible()
        for bad in ("#FF0000", "#FE0000", "#000000", "#XYZ"):
            demo.end_entry.set_text(bad)
            demo.apply()
            assert not demo.timer and not demo.busy
        demo.end_entry.set_text("#0000FF")
        for pace, ms in enumerate((1500, 1000, 500)):
            demo.pace.set_active(pace)
            with patch.object(k.GLib, "timeout_add", wraps=GLib.timeout_add) as timer:
                demo.apply()
                timer.assert_called_once_with(ms, demo.tick)
            pump()
            assert demo.timer and demo.last == (50, 0, 0, 3)
        pump(0.55)
        assert demo.last == (49, 0, 1, 3)
        demo.end_entry.set_text("#00FF00")
        assert not demo.timer
        for kind in (k.RAINBOW, k.BREATH):
            demo.mode.set_active(kind)
            assert not demo.end_row.get_visible()
            demo.apply()
            pump()
            assert demo.timer
            demo.tick()
            pump()
            assert demo.last[:3] != (50, 0, 0)
        assert not demo.close() and not demo.timer
        demo.win.destroy()
    print("Modo de demonstração isolado OK")


if __name__ == "__main__":
    if "--demo" in sys.argv:
        simulate()
    else:
        transitions()
        run()
        import subprocess

        subprocess.run([sys.executable, "-I", __file__, "--demo"], check=True)
