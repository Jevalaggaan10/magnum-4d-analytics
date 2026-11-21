from pathlib import Path

import pytest

pytest.importorskip('streamlit')
from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parent.parent / 'app.py'


@pytest.mark.parametrize('operator', ['damacai', 'magnum'])
def test_app_renders(operator):
    app = AppTest.from_file(str(APP), default_timeout=120).run()
    app.sidebar.radio[0].set_value(operator).run()
    assert not app.exception
