"""Check both rawpy entry paths without distributing a camera original."""
import io
import sys
import unittest
import zipfile
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock, patch

from camera import load


class CameraInputTests(unittest.TestCase):
    def test_rawpy_receives_filename_or_binary_stream(self):
        rawpy = Mock()
        rawpy.imread.side_effect = OSError("stop at decoder boundary")
        with TemporaryDirectory() as tmp, patch.dict(sys.modules, {"rawpy":rawpy}):
            filename = Path(tmp)/"frame13-example.ARW"
            with self.assertRaisesRegex(OSError, "decoder boundary"):
                load(filename)
            rawpy.imread.assert_called_once_with(str(filename))
            archive = Path(tmp)/"test.zip"
            with zipfile.ZipFile(archive, "w") as z:
                z.writestr("test/digital/"+filename.name, b"example")
            with self.assertRaisesRegex(OSError, "decoder boundary"):
                load(archive, "13")
            stream = rawpy.imread.call_args.args[0]
            self.assertIsInstance(stream, io.BytesIO)
            self.assertEqual(stream.read(), b"example")
