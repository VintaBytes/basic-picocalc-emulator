"""Feedback 2026-12: RANDOM, INPUT$, INPUT # and LINE clipping."""
import pytest
from basic_cde.core.machine import BasicMachine
from basic_cde.core.expressions import BasicError
from basic_cde.devices.drives import VirtualDrives
from basic_cde.app.session import BasicSession


def test_random_binary_read_and_write(tmp_path):
    drives = VirtualDrives(a=tmp_path)
    src = ('OPEN "A:/rec.bin" FOR RANDOM AS #1\n'
           'PRINT #1,"ABC";\n'
           'CLOSE #1\n'
           'OPEN "A:/rec.bin" FOR RANDOM AS #1\n'
           'PRINT LOC(#1);":";LOF(#1)\n'
           'SEEK #1,1\n'
           'S$=INPUT$(3,#1)\n'
           'PRINT S$\n'
           'CLOSE #1\nEND')
    assert BasicMachine(src, drives=drives).run() == "4:3\nABC\n"
    assert (tmp_path / 'rec.bin').read_bytes() == b'ABC'


def test_input_dollars_sequential_and_eof(tmp_path):
    (tmp_path / 'record.txt').write_text('abcdef', encoding='utf-8')
    src = ('OPEN "A:/record.txt" FOR INPUT AS #1\n'
           'PRINT INPUT$(2,#1)\n'
           'PRINT INPUT$(20,#1)\n'
           'PRINT EOF(#1)\nCLOSE #1\nEND')
    assert BasicMachine(src, drives=VirtualDrives(a=tmp_path)).run() == 'ab\ncdef\n1\n'


def test_input_hash_file_field_and_numbers(tmp_path):
    (tmp_path / 'record.txt').write_text('"hello, world",42\n', encoding='utf-8')
    src = ('OPEN "A:/record.txt" FOR INPUT AS #1\n'
           'INPUT #1, TEXT$, N\n'
           'PRINT TEXT$;":";N\n'
           'CLOSE #1\nEND')
    assert BasicMachine(src, drives=VirtualDrives(a=tmp_path)).run() == 'hello, world:42\n'


def test_input_dollars_requires_numeric_count(tmp_path):
    (tmp_path / 'record.txt').write_bytes(b'hi')
    source = ('A$="2"\n'
              'OPEN "A:/record.txt" FOR INPUT AS #1\n'
              'PRINT INPUT$(A$,#1)\nEND')
    with pytest.raises(BasicError, match='cantidad'):
        BasicMachine(source, drives=VirtualDrives(a=tmp_path)).run()


def test_line_320_is_outside_320px_viewport():
    session = BasicSession('LINE 320,0,320,320\nEND')
    for _ in range(10):
        if session.step().state == 'finished':
            break
    assert session.display.framebuffer.get_pixel(319, 90)[:3] == (0, 0, 0)
    visible = BasicSession('LINE 319,0,319,319\nEND')
    for _ in range(10):
        if visible.step().state == 'finished':
            break
    assert visible.display.framebuffer.get_pixel(319,90)[:3] != (0, 0, 0)


def test_line_crossing_screen_edge_is_clipped_not_discarded():
    # A line partly outside the viewport must keep all visible pixels.
    session = BasicSession('LINE 310,20,330,20\nEND')
    for _ in range(10):
        if session.step().state == 'finished':
            break
    assert session.display.framebuffer.get_pixel(310, 20)[:3] != (0, 0, 0)
    assert session.display.framebuffer.get_pixel(319, 20)[:3] != (0, 0, 0)
    assert session.display.framebuffer.get_pixel(309, 20)[:3] == (0, 0, 0)


def test_line_crossing_left_edge_is_clipped_not_discarded():
    session = BasicSession('LINE -10,40,10,40\nEND')
    for _ in range(10):
        if session.step().state == 'finished':
            break
    assert session.display.framebuffer.get_pixel(0, 40)[:3] != (0, 0, 0)
    assert session.display.framebuffer.get_pixel(10, 40)[:3] != (0, 0, 0)
