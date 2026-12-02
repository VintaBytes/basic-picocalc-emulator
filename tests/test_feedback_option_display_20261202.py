"""Virtual FILES pagination is governed by OPTION DISPLAY."""
import pytest
from basic_cde.app.direct import DirectConsole, DirectCommandError


def test_option_display_command():
    ready = DirectConsole()
    result = ready.execute('OPTION DISPLAY 18,72')
    assert (result.action, result.argument) == ('option_display', '18,72')
    result = ready.execute('option display 23')
    assert (result.action, result.argument) == ('option_display', '23,')


@pytest.mark.parametrize('command', ['OPTION DISPLAY', 'OPTION DISPLAY 0',
                                     'OPTION DISPLAY -1', 'OPTION DISPLAY 300'])
def test_option_display_invalid(command):
    with pytest.raises(DirectCommandError, match='OPTION DISPLAY'):
        DirectConsole().execute(command)
