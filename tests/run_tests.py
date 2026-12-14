from pathlib import Path
import subprocess
import sys


def main() -> int:
    repo_root = Path(__file__).resolve().parent.parent
    vole_script = repo_root / "vole.py"
    tests_dir = repo_root / "tests"

    test_files = sorted(tests_dir.glob("test_*.txt"))
    if not test_files:
        print("Hic test_*.txt dosyasi bulunamadi.")
        return 1

    passed = 0
    failed = 0

    for test_path in test_files:
        expected_path = test_path.with_suffix(".expected")
        if not expected_path.exists():
            print(f"[SKIP] {test_path.name}: .expected dosyasi eksik")
            failed += 1
            continue

        proc = subprocess.run(
            [sys.executable, str(vole_script), str(test_path)],
            capture_output=True,
            text=True,
            cwd=str(repo_root),
        )

        actual = proc.stdout.replace("\r\n", "\n").strip()
        expected = expected_path.read_text(encoding="utf-8").replace("\r\n", "\n").strip()

        if actual == expected:
            print(f"[PASS] {test_path.name}")
            passed += 1
        else:
            print(f"[FAIL] {test_path.name}")
            print("--- BEKLENEN ---")
            print(expected)
            print("--- GERCEKLESEN ---")
            print(actual)
            if proc.stderr:
                print("--- STDERR ---")
                print(proc.stderr.strip())
            failed += 1

    print(f"\nOzet: {passed} gecti, {failed} kaldi (Toplam: {passed + failed})")
    return 0 if failed == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
