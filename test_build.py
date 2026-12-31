"""Checks that can run without CK3, Steam or a dmcq checkout."""
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

import build


class UnifiedMod(unittest.TestCase):
    def test_sources(self):
        for use_git in (False, True):
            manifest, overrides = build.manifest_for(use_git)
            with self.subTest(git=use_git):
                outputs = manifest["outputs"]
                patches = manifest["patches"]
                self.assertEqual(manifest["id"], "cq_zhouxia")
                self.assertLessEqual(patches.keys(), outputs.keys())
                self.assertEqual(len(outputs), len({k.casefold() for k in outputs}))
                self.assertEqual(sum(p["from"] == "workshop" for p in patches.values()),
                                 5 if use_git else 0)
                for name in outputs:
                    path = build.relative(name)
                    if name in patches:
                        self.assertIn(patches[name]["from"], {"game", "parent", "workshop"})
                        continue
                    folder = build.GIT_DIR if name in overrides else build.ROOT
                    self.assertEqual(sha256(build.raw(folder / "src" / path)).hexdigest(),
                                     outputs[name], name)
                local = build.GIT_DIR if use_git else build.ROOT
                actual = {f.relative_to(local / "src").as_posix()
                          for f in (local / "src").rglob("*") if f.is_file()}
                self.assertSetEqual(actual, overrides if use_git else outputs.keys() - patches.keys())
                descriptor = (local / "src/descriptor.mod").read_text("utf-8-sig")
                self.assertIn('dependencies={ "大梦春秋III" }', descriptor)
                self.assertIn('picture="thumbnail.png"', descriptor)
                self.assertIn('replace_path="history/characters/han"', descriptor)
                self.assertNotRegex(descriptor, r"(?m)^(path|remote_file_id)=")
                self.assertEqual("events/cq_rf_aid.txt" in outputs, use_git)
                self.assertIn("common/scripted_triggers/cq_assembly_session.txt", outputs)

    def test_integrated_gameplay(self):
        src = build.ROOT / "src"
        hook = (src / "common/on_action/zz_cq_chu_settlement.txt").read_text("utf-8-sig")
        self.assertIn("game_start_date = 3984.12.1", hook)
        self.assertEqual(hook.count("start_tributary = {"), 5)
        self.assertEqual(hook.count("cq_rf_begin = {"), 47)
        for name in ("cq_huayi", "cq_league"):
            self.assertTrue((src / f"common/situation/situations/{name}.txt").is_file())
        rescue = (src / "common/scripted_triggers/cq_rescue.txt").read_text("utf-8-sig")
        self.assertIn("cq_world_chair_live = yes", rescue)
        self.assertIn("cq_asm_lord_trigger = yes", rescue)
        self.assertNotIn("cq_rescue_enabled", rescue)
        notice = (src / "localization/simp_chinese/cq_bc636_l_simp_chinese.yml").read_text("utf-8-sig")
        self.assertNotIn("选装", notice)
        self.assertIn("前770年", notice)

    def test_patch_checks_normalized_source_and_recreates_exact_output(self):
        patch = {"source_sha256": sha256("甲\n乙".encode()).hexdigest(),
                 "ops": [[0, 2], "丙"], "bom": True, "crlf": True}
        with TemporaryDirectory() as tmp:
            source = Path(tmp) / "upstream"
            for data in ("甲\n乙", "\ufeff甲\r\n乙"):
                source.write_bytes(data.encode())
                self.assertEqual(build.restore(source, patch), "甲\r\n丙".encode("utf-8-sig"))
            source.write_bytes("甲\n丁".encode())
            with self.assertRaisesRegex(ValueError, "version mismatch"):
                build.restore(source, patch)

    def test_no_unsafe_paths(self):
        for key in ("../foo", "/foo", "C:/foo", "a\\b", "a//b", "CON.txt"):
            with self.subTest(key=key), self.assertRaises(ValueError):
                build.relative(key)

    def test_publish_refuses_mixed_builds(self):
        with TemporaryDirectory() as tmp:
            dest = Path(tmp) / "out"
            files = {"descriptor.mod": b"inner", "common/first.txt": b"one"}
            build.publish(dest, build.MOD, files, b"outer", {})
            with self.assertRaises(ValueError):
                build.publish(dest, build.MOD, dict(files, extra=b"new"), b"outer", {})
            build.verify_tree(dest / build.MOD, files)


if __name__ == "__main__":
    unittest.main()
