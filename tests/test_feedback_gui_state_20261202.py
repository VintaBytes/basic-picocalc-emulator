"""Worker completion must expose the final variables to READY."""
import pytest
pytest.importorskip('PySide6')
from basic_cde.gui.window import ExecutionWorker
from basic_cde.devices.drives import VirtualDrives


def test_worker_emits_finished_global_variables(tmp_path):
    worker = ExecutionWorker('VALUE=42\nEND', drives=VirtualDrives(a=tmp_path))
    snapshots = []
    completions = []
    worker.variables_finished.connect(snapshots.append)
    worker.completed.connect(completions.append)
    worker.run()  # deterministic synchronous worker drive; no Qt event loop needed
    assert completions == ['READY']
    assert snapshots and snapshots[0][0]['VALUE'] == 42
