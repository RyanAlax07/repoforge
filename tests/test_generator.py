import tempfile
import unittest
from pathlib import Path

from repoforge.generator import build_files, validate_name, write_project


class GeneratorTests(unittest.TestCase):
    def test_validates_repository_name(self):
        validate_name("my-project")
        with self.assertRaises(ValueError):
            validate_name("../bad")

    def test_build_python_project(self):
        files = build_files("sample-app", "python", "Sample application", "mit")
        self.assertIn("README.md", files)
        self.assertIn("LICENSE", files)
        self.assertIn("pyproject.toml", files)
        self.assertIn("CI", files[".github/workflows/ci.yml"])

    def test_write_project_refuses_existing_content(self):
        with tempfile.TemporaryDirectory() as directory:
            destination = Path(directory) / "project"
            write_project(destination, {"README.md": "Hello"})
            with self.assertRaises(FileExistsError):
                write_project(destination, {"README.md": "Again"})


if __name__ == "__main__":
    unittest.main()
