"""Offline regression tests for sibling installation, conflict handling and style/core routing."""
import importlib.util,json,os,subprocess,sys,tempfile,unittest
from pathlib import Path
REPO=Path(__file__).resolve().parents[1]
spec=importlib.util.spec_from_file_location("installer",REPO/"scripts/install_style.py");inst=importlib.util.module_from_spec(spec);spec.loader.exec_module(inst)
class BundleTests(unittest.TestCase):
    def setUp(self):
        scratch=(REPO/"private-archive").resolve();scratch.mkdir(exist_ok=True)
        self.temp=tempfile.TemporaryDirectory(prefix="skills-",dir=scratch)
        self.root=Path(self.temp.name).resolve()
        assert self.root.parent==scratch  # verify bounded cleanup target before teardown
    def tearDown(self):self.temp.cleanup()
    def command(self,*a):
        return subprocess.run([sys.executable,str(REPO/"scripts/install_style.py"),*map(str,a)],capture_output=True,text=True,encoding="utf-8",errors="replace",env={**os.environ,"PYTHONUTF8":"1"})
    def test_installs_siblings_and_verifies_cross_skill_links(self):
        target=self.root/"agent/skills"
        p=self.command("--skills-root",target);self.assertEqual(p.returncode,0,p.stderr)
        p=subprocess.run([sys.executable,str(REPO/"scripts/verify_style.py"),"--skills-root",str(target)],capture_output=True,text=True,encoding="utf-8",errors="replace")
        self.assertEqual(p.returncode,0,p.stdout+p.stderr)
    def test_legacy_target_keeps_dependencies(self):
        target=self.root/"agent/pi-ensayo-cinematografico"
        p=self.command("--target",target);self.assertEqual(p.returncode,0,p.stderr)
        for n in inst.NAMES:self.assertTrue((target.parent/n/"SKILL.md").is_file())
    def test_conflict_preflight_prevents_partial_other_root(self):
        a=self.root/"a";b=self.root/"b"
        p=self.command("--skills-root",a);self.assertEqual(p.returncode,0,p.stderr)
        custom=a/"pi-ensayo-reflexivo-melancolico/SKILL.md";custom.write_text("my custom skill",encoding="utf-8")
        p=self.command("--skills-root",b,"--skills-root",a)
        self.assertNotEqual(p.returncode,0);self.assertFalse(b.exists());self.assertEqual(custom.read_text(),"my custom skill")
    def test_update_backs_up_and_preserves_unrelated(self):
        target=self.root/"skills";self.assertEqual(self.command("--skills-root",target).returncode,0)
        p=target/"produccion-audiovisual/SKILL.md";p.write_text("custom version",encoding="utf-8")
        extra=target/"another-skill/SKILL.md";extra.parent.mkdir();extra.write_text("untouched",encoding="utf-8")
        self.assertEqual(self.command("--skills-root",target,"--update").returncode,0)
        backups=list(p.parent.glob("SKILL.md.before-update-*"));self.assertEqual(len(backups),1);self.assertEqual(backups[0].read_text(),"custom version")
        self.assertEqual(extra.read_text(),"untouched")
    def test_dry_run_writes_nothing(self):
        target=self.root/"empty";self.assertEqual(self.command("--skills-root",target,"--dry-run").returncode,0);self.assertFalse(target.exists())
    def test_style_does_not_duplicate_generic_planner(self):
        self.assertTrue((REPO/"skills/produccion-audiovisual/scripts/plan_invalidacion.py").is_file())
        self.assertFalse((REPO/"skills/pi-ensayo-reflexivo-melancolico/scripts/plan_invalidacion.py").exists())
        mood=(REPO/"skills/pi-ensayo-reflexivo-melancolico/SKILL.md").read_text(encoding="utf-8")
        core=(REPO/"skills/produccion-audiovisual/SKILL.md").read_text(encoding="utf-8")
        self.assertIn("../produccion-audiovisual/SKILL.md",mood)
        self.assertNotIn("Montserrat **Black real",core)
        self.assertNotIn("R7",core)
if __name__=="__main__":unittest.main()
