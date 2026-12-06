"""Polecenia projektu (polecenia-projektow.json): zgoda właściciela na budowanie w jednym projekcie."""
import json
import os
import tempfile
import unittest

from wspolne import agents


class ProjectCommands(unittest.TestCase):
    def read(self, data, pid):
        with tempfile.TemporaryDirectory() as d:
            path = os.path.join(d, "p.json")
            with open(path, "w", encoding="utf-8") as f:
                f.write(data if isinstance(data, str) else json.dumps(data))
            return agents.project_commands(pid, path)

    def test_only_listed_project(self):
        data = {"a": ["npm ci", "npm run build"]}
        self.assertEqual(self.read(data, "a"), ["npm ci", "npm run build"])
        self.assertEqual(self.read(data, "b"), [])

    def test_other_commands_skipped(self):
        bad = ["rm -rf x", "npm run build && rm x", "npm install x", "dotnet run", "npm run a;b", "npm ci\n", "*", 5]
        self.assertEqual(self.read({"a": bad + ["dotnet build"]}, "a"), ["dotnet build"])

    def test_bad_file(self):
        self.assertEqual(self.read("[1]", "a"), [])
        self.assertEqual(self.read("{", "a"), [])
        self.assertEqual(agents.project_commands("a", "/nie/ma"), [])

    def test_rules(self):
        self.assertEqual(agents.project_command_tools(["npm ci"]), ["Bash(npm ci)", "Bash(npm ci:*)"])
        self.assertEqual(agents.project_command_rules([]), [])
        self.assertIn("`npm ci`", agents.project_command_rules(["npm ci"])[0])

    def test_repo_file(self):
        with open(agents.PROJECT_COMMANDS, encoding="utf-8") as f:
            data = json.load(f)
        for pid, items in data.items():
            self.assertEqual(agents.project_commands(pid), items)


if __name__ == "__main__":
    unittest.main()
