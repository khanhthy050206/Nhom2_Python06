"""Đọc/ghi JSON an toàn, tự sao lưu trước khi thay thế dữ liệu."""
import json
import os
import shutil
from datetime import datetime
from pathlib import Path


class JSONStore:
    def __init__(self, path, default=None):
        self.path = Path(path)
        self.default = [] if default is None else default
        self.backup_dir = self.path.parent / "backups"
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def read(self):
        if not self.path.exists():
            self.write(self.default, make_backup=False)
            return self.default.copy() if isinstance(self.default, list) else dict(self.default)
        try:
            with self.path.open("r", encoding="utf-8") as file:
                content = file.read()
                if not content.strip(): return self.default.copy() if isinstance(self.default, list) else dict(self.default)
                data = json.loads(content)
            if not isinstance(data, type(self.default)):
                raise ValueError(f"Cấu trúc dữ liệu trong {self.path.name} không đúng.")
            return data
        except json.JSONDecodeError as exc:
            raise ValueError(f"File {self.path.name} bị sai định dạng JSON: {exc}") from exc
        except PermissionError as exc:
            raise PermissionError(f"Không có quyền đọc {self.path.name}.") from exc

    def write(self, data, make_backup=True):
        self.path.parent.mkdir(parents=True, exist_ok=True)
        if make_backup and self.path.exists() and self.path.stat().st_size > 0:
            self.backup_dir.mkdir(parents=True, exist_ok=True)
            stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
            shutil.copy2(self.path, self.backup_dir / f"{self.path.stem}_{stamp}.json")
        temp = self.path.with_suffix(self.path.suffix + ".tmp")
        try:
            with temp.open("w", encoding="utf-8") as file:
                json.dump(data, file, ensure_ascii=False, indent=4)
                file.flush()
                os.fsync(file.fileno())
            os.replace(temp, self.path)
        except OSError:
            if temp.exists(): temp.unlink()
            raise

    def restore_latest(self):
        candidates = sorted(self.backup_dir.glob(f"{self.path.stem}_*.json")) if self.backup_dir.exists() else []
        if not candidates: raise FileNotFoundError("Không tìm thấy bản sao lưu.")
        shutil.copy2(candidates[-1], self.path)
        return candidates[-1]
