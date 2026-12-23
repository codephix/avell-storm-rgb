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
            panel.stop()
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
        demo.win.destroy()
    print("Modo de demonstração isolado OK")


if __name__ == "__main__":
    if "--demo" in sys.argv:
        simulate()
    else:
        run()
        import subprocess

        subprocess.run([sys.executable, "-I", __file__, "--demo"], check=True)
