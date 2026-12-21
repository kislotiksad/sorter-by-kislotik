import os
import shutil
import webbrowser
import json
from pathlib import Path
from datetime import datetime

CONFIG_FILE = "sorter_config.json"

CATEGORIES = {
    "Images": [".jpg", ".jpeg", ".png", ".gif", ".bmp", ".svg", ".webp", ".ico"],
    "Documents": [".pdf", ".doc", ".docx", ".txt", ".xlsx", ".pptx", ".csv", ".md"],
    "Soft": [".exe", ".msi", ".dmg", ".apk"],
    "Archives": [".zip", ".rar", ".7z", ".tar.gz", ".tar", ".bz2"],
    "Video": [".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv"],
    "Audio": [".mp3", ".wav", ".flac", ".ogg", ".m4a", ".wma"],
    "Code": [".py", ".js", ".ts", ".tsx", ".jsx", ".html", ".css", ".json", ".xml", 
             ".cpp", ".c", ".h", ".java", ".php", ".rb", ".go", ".rs", ".swift", ".kt"],
    "DevTools": [".dll", ".bin", ".so", ".dylib", ".sys", ".db", ".sqlite"],
    "Torrents": [".torrent", ".magnet"],
}

TRASH_EXTENSIONS = {".tmp", ".crdownload", ".part"}
DOWNLOADS_DIR = Path.home() / "Downloads"


def get_target_root():
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                config = json.load(f)
                path = Path(config["target_root"])
                if path.exists() and path.is_dir():
                    return path
                else:
                    print(f"⚠️  Папка из конфига не найдена: {path}")
        except Exception:
            print("⚠️  Ошибка чтения конфига.")

    while True:
        user_input = input("\n📂 Введите полный путь для сортировки (например, D:/SortedFiles): ").strip()
        target = Path(user_input)
        if target.exists() and target.is_dir():
            try:
                with open(CONFIG_FILE, "w", encoding="utf-8") as f:
                    json.dump({"target_root": str(target)}, f, indent=4)
                print(f"✅ Путь сохранён: {target}")
                return target
            except Exception as e:
                print(f"❌ Не удалось сохранить конфиг: {e}")
                return target
        else:
            print(f"❌ Путь не найден или это не папка. Попробуйте снова.")

TARGET_ROOT = get_target_root()
REPORTS_DIR = TARGET_ROOT / "Reports"


def get_category(file_path: Path) -> str | None:
    name_lower = file_path.name.lower()
    if name_lower.endswith(".tar.gz"):
        return "Archives"
    ext = file_path.suffix.lower()
    for category, extensions in CATEGORIES.items():
        if ext in extensions:
            return category
    return None


def get_unique_path(target_dir: Path, filename: str) -> Path:
    target_path = target_dir / filename
    if not target_path.exists():
        return target_path
    stem = Path(filename).stem
    suffix = Path(filename).suffix
    counter = 1
    while True:
        new_name = f"{stem}_{counter}{suffix}"
        target_path = target_dir / new_name
        if not target_path.exists():
            return target_path
        counter += 1


def clean_trash(downloads_dir: Path, log: list) -> int:
    deleted_count = 0
    try:
        for item in downloads_dir.iterdir():
            if item.is_dir():
                continue
            ext = item.suffix.lower()
            if ext in TRASH_EXTENSIONS:
                try:
                    item.unlink()
                    log.append({
                        "action": "🗑️ Удалён (мусор)",
                        "file": item.name,
                        "from": str(item),
                        "to": "—",
                        "status": "✅ Успешно",
                        "time": datetime.now().strftime("%H:%M:%S"),
                    })
                    deleted_count += 1
                    print(f"  🗑️  Удалён мусор: {item.name}")
                except PermissionError:
                    log.append({
                        "action": "🗑️ Удалён (мусор)",
                        "file": item.name,
                        "from": str(item),
                        "to": "—",
                        "status": "❌ Ошибка доступа",
                        "time": datetime.now().strftime("%H:%M:%S"),
                    })
                    print(f"  ⚠️  Нет доступа для удаления: {item.name}")
                except Exception as e:
                    log.append({
                        "action": "🗑️ Удалён (мусор)",
                        "file": item.name,
                        "from": str(item),
                        "to": "—",
                        "status": f"❌ Ошибка: {e}",
                        "time": datetime.now().strftime("%H:%M:%S"),
                    })
                    print(f"  ⚠️  Ошибка при удалении {item.name}: {e}")
    except Exception as e:
        print(f"⚠️  Ошибка при сканировании папки Загрузок: {e}")
    return deleted_count


def sort_files(downloads_dir: Path, log: list) -> dict:
    stats = {cat: 0 for cat in CATEGORIES}
    stats["Без категории"] = 0
    stats["Ошибки"] = 0
    try:
        for item in downloads_dir.iterdir():
            if item.is_dir():
                continue
            category = get_category(item)
            if category is None:
                stats["Без категории"] += 1
                log.append({
                    "action": "⏭️ Пропущен",
                    "file": item.name,
                    "from": str(item),
                    "to": "—",
                    "status": "Нет подходящей категории",
                    "time": datetime.now().strftime("%H:%M:%S"),
                })
                continue
            target_dir = TARGET_ROOT / category
            try:
                target_dir.mkdir(parents=True, exist_ok=True)
            except Exception as e:
                print(f"  ⚠️  Не удалось создать папку {target_dir}: {e}")
                stats["Ошибки"] += 1
                continue
            unique_path = get_unique_path(target_dir, item.name)
            try:
                shutil.move(str(item), str(unique_path))
                stats[category] += 1
                log.append({
                    "action": f"📁 → {category}",
                    "file": item.name,
                    "from": str(item),
                    "to": str(unique_path),
                    "status": "✅ Перемещён",
                    "time": datetime.now().strftime("%H:%M:%S"),
                })
                print(f"  📁 {item.name} → {category}/")
            except PermissionError:
                stats["Ошибки"] += 1
                log.append({
                    "action": f"📁 → {category}",
                    "file": item.name,
                    "from": str(item),
                    "to": str(unique_path),
                    "status": "❌ Ошибка доступа",
                    "time": datetime.now().strftime("%H:%M:%S"),
                })
                print(f"  ⚠️  Нет доступа: {item.name}")
            except Exception as e:
                stats["Ошибки"] += 1
                log.append({
                    "action": f"📁 → {category}",
                    "file": item.name,
                    "from": str(item),
                    "to": str(unique_path),
                    "status": f"❌ Ошибка: {e}",
                    "time": datetime.now().strftime("%H:%M:%S"),
                })
                print(f"  ⚠️  Ошибка при перемещении {item.name}: {e}")
    except Exception as e:
        print(f"⚠️  Критическая ошибка при сортировке: {e}")
    return stats


def generate_html_report(log: list, stats: dict, deleted_count: int) -> Path:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    now = datetime.now()
    report_name = f"report_{now.strftime('%Y-%m-%d_%H-%M-%S')}.html"
    report_path = REPORTS_DIR / report_name
    total_moved = sum(v for k, v in stats.items() if k not in ("Без категории", "Ошибки"))
    total_skipped = stats.get("Без категории", 0)
    total_errors = stats.get("Ошибки", 0)
    table_rows = ""
    for entry in log:
        if "✅" in entry["status"]:
            row_class = "success"
        elif "❌" in entry["status"]:
            row_class = "error"
        else:
            row_class = "skipped"
        table_rows += f"""
            <tr class="{row_class}">
                <td>{entry["time"]}</td>
                <td>{entry["action"]}</td>
                <td title="{entry["file"]}">{entry["file"]}</td>
                <td class="path-cell" title="{entry["from"]}">{entry["from"]}</td>
                <td class="path-cell" title="{entry["to"]}">{entry["to"]}</td>
                <td>{entry["status"]}</td>
            </tr>"""
    category_rows = ""
    icons = {
        "Images": "🖼️", "Documents": "📄", "Soft": "💿",
        "Archives": "📦", "Video": "🎬", "Audio": "🎵",
        "Code": "💻", "DevTools": "🛠️", "Torrents": "🧲",
    }
    for category, count in stats.items():
        if category in ("Без категории", "Ошибки"):
            continue
        icon = icons.get(category, "📂")
        category_rows += f"""
            <tr>
                <td>{icon} {category}</td>
                <td style="font-weight:700;font-size:1.2em;color:#00d2ff">{count}</td>
            </tr>"""
    html_content = f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Отчёт сортировки — {now.strftime('%d.%m.%Y %H:%M')}</title>
    <style>
        * {{ margin:0; padding:0; box-sizing:border-box; }}
        body {{ font-family:'Segoe UI',Tahoma,Geneva,Verdana,sans-serif; background:linear-gradient(135deg,#0f0c29,#302b63,#24243e); color:#e0e0e0; min-height:100vh; padding:30px; }}
        .header {{ text-align:center; margin-bottom:30px; padding:30px; background:rgba(255,255,255,0.05); border-radius:16px; backdrop-filter:blur(10px); border:1px solid rgba(255,255,255,0.1); }}
        .header h1 {{ font-size:2em; background:linear-gradient(90deg,#00d2ff,#7b2ff7); -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text; margin-bottom:8px; }}
        .header p {{ color:#aaa; font-size:1.1em; }}
        .stats-grid {{ display:grid; grid-template-columns:repeat(auto-fit,minmax(200px,1fr)); gap:16px; margin-bottom:30px; }}
        .stat-card {{ background:rgba(255,255,255,0.06); border-radius:12px; padding:20px; text-align:center; border:1px solid rgba(255,255,255,0.08); transition:transform 0.2s; }}
        .stat-card:hover {{ transform:translateY(-3px); }}
        .stat-card .number {{ font-size:2.5em; font-weight:700; display:block; margin-bottom:5px; }}
        .stat-card .label {{ color:#999; font-size:0.9em; text-transform:uppercase; letter-spacing:1px; }}
        .stat-card.total .number {{ color:#00d2ff; }}
        .stat-card.deleted .number {{ color:#ff6b6b; }}
        .stat-card.moved .number {{ color:#51cf66; }}
        .stat-card.skipped .number {{ color:#ffd43b; }}
        .stat-card.errors .number {{ color:#ff8787; }}
        .section {{ background:rgba(255,255,255,0.05); border-radius:16px; padding:24px; margin-bottom:30px; border:1px solid rgba(255,255,255,0.08); }}
        .section h2 {{ font-size:1.4em; margin-bottom:16px; color:#fff; }}
        table {{ width:100%; border-collapse:collapse; font-size:0.9em; }}
        th {{ background:rgba(123,47,247,0.3); color:#fff; padding:12px 16px; text-align:left; font-weight:600; text-transform:uppercase; font-size:0.8em; letter-spacing:1px; }}
        th:first-child {{ border-radius:8px 0 0 0; }}
        th:last-child {{ border-radius:0 8px 0 0; }}
        td {{ padding:10px 16px; border-bottom:1px solid rgba(255,255,255,0.05); }}
        tr:hover {{ background:rgba(255,255,255,0.03); }}
        .success td {{ border-left:3px solid #51cf66; }}
        .error td {{ border-left:3px solid #ff6b6b; }}
        .skipped td {{ border-left:3px solid #ffd43b; }}
        .path-cell {{ max-width:250px; overflow:hidden; text-overflow:ellipsis; white-space:nowrap; color:#aaa; font-size:0.85em; }}
        .footer {{ text-align:center; padding:20px; color:#666; font-size:0.85em; }}
        @media (max-width:768px) {{ body {{ padding:15px; }} .header h1 {{ font-size:1.4em; }} .path-cell {{ max-width:120px; }} }}
    </style>
</head>
<body>
    <div class="header">
        <h1>📂 Отчёт сортировки файлов</h1>
        <p>Дата: {now.strftime('%d.%m.%Y')} | Время: {now.strftime('%H:%M:%S')}</p>
        <p>Источник: {DOWNLOADS_DIR}</p>
        <p>Цель: {TARGET_ROOT}</p>
    </div>
    <div class="stats-grid">
        <div class="stat-card total"><span class="number">{len(log)}</span><span class="label">Всего операций</span></div>
        <div class="stat-card moved"><span class="number">{total_moved}</span><span class="label">Перемещено</span></div>
        <div class="stat-card deleted"><span class="number">{deleted_count}</span><span class="label">Удалено (мусор)</span></div>
        <div class="stat-card skipped"><span class="number">{total_skipped}</span><span class="label">Пропущено</span></div>
        <div class="stat-card errors"><span class="number">{total_errors}</span><span class="label">Ошибки</span></div>
    </div>
    <div class="section">
        <h2>📊 Распределение по категориям</h2>
        <table>
            <thead><tr><th>Категория</th><th>Файлов</th></tr></thead>
            <tbody>{category_rows}</tbody>
        </table>
    </div>
    <div class="section">
        <h2>📋 Журнал действий</h2>
        <table>
            <thead><tr><th>Время</th><th>Действие</th><th>Файл</th><th>Откуда</th><th>Куда</th><th>Статус</th></tr></thead>
            <tbody>{table_rows}</tbody>
        </table>
    </div>
    <div class="footer"><p>File Sorter v1.0 | Сгенерировано автоматически</p></div>
</body>
</html>"""
    try:
        report_path.write_text(html_content, encoding="utf-8")
        print(f"\n📄 Отчёт сохранён: {report_path}")
    except Exception as e:
        print(f"⚠️  Ошибка при создании отчёта: {e}")
    return report_path


def main():
    print("=" * 60)
    print("🚀 ЗАПУСК СКРИПТА СОРТИРОВКИ ФАЙЛОВ")
    print("=" * 60)
    if not DOWNLOADS_DIR.exists():
        print(f"❌ Папка Загрузок не найдена: {DOWNLOADS_DIR}")
        return
    print(f"\n📂 Папка Загрузок: {DOWNLOADS_DIR}")
    print(f"🎯 Целевая папка:  {TARGET_ROOT}")
    try:
        TARGET_ROOT.mkdir(parents=True, exist_ok=True)
    except Exception as e:
        print(f"❌ Не удалось создать целевую папку: {e}")
        return
    log = []
    print("\n" + "─" * 40)
    print("🧹 ЭТАП 1: Очистка мусорных файлов...")
    print("─" * 40)
    deleted_count = clean_trash(DOWNLOADS_DIR, log)
    print(f"   Итого удалено мусора: {deleted_count}")
    print("\n" + "─" * 40)
    print("📁 ЭТАП 2: Сортировка файлов по категориям...")
    print("─" * 40)
    stats = sort_files(DOWNLOADS_DIR, log)
    print("\n   📊 Статистика:")
    for category, count in stats.items():
        if count > 0:
            print(f"      {category}: {count}")
    print("\n" + "─" * 40)
    print("📄 ЭТАП 3: Генерация HTML-отчёта...")
    print("─" * 40)
    report_path = generate_html_report(log, stats, deleted_count)
    if report_path.exists():
        print("\n🌐 Открываю отчёт в браузере...")
        try:
            webbrowser.open(report_path.as_uri())
        except Exception as e:
            print(f"⚠️  Не удалось открыть браузер: {e}")
            print(f"   Отчёт доступен по пути: {report_path}")
    print("\n" + "=" * 60)
    print("✅ СОРТИРОВКА ЗАВЕРШЕНА!")
    print("=" * 60)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n⚠️  Скрипт прерван пользователем (Ctrl+C)")
    except Exception as e:
        print(f"\n❌ Критическая ошибка: {e}")