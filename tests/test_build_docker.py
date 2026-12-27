import shutil
import subprocess
import unittest
from pathlib import Path


@unittest.skipUnless(shutil.which('bash'), 'build_docker.sh requires Bash')
class DockerBuildTests(unittest.TestCase):
    def run_build(self, fail_at):
        # Stub Git and Docker so the test needs neither a checkout nor a daemon.
        return subprocess.run(
            ['bash', '-c', '''
                fail_at=$1
                calls=0
                git() { echo test-revision; }
                docker() {
                    echo "$1" >&2
                    calls=$((calls + 1))
                    if [[ $calls == "$fail_at" ]]; then return 42; fi
                }
                source ./build_docker.sh 2.0
            ''', 'test', str(fail_at)],
            cwd=Path(__file__).resolve().parents[1],
            capture_output=True, text=True,
        )

    def test_failure_stops_build_and_suppresses_push_hint(self):
        for step in (1, 2, 3):
            with self.subTest(step=step):
                result = self.run_build(step)
                self.assertEqual(42, result.returncode, result.stderr)
                self.assertEqual(['build', 'tag', 'tag'][:step], result.stderr.splitlines())
                self.assertNotIn('docker push', result.stdout)

    def test_push_hint_after_successful_build_and_tags(self):
        result = self.run_build(0)
        self.assertEqual(0, result.returncode, result.stderr)
        self.assertEqual(['build', 'tag', 'tag'], result.stderr.splitlines())
        self.assertIn('docker push izrik/tudor:2.0', result.stdout)
