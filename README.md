# Notepad Menu Scraper POC

A Python proof-of-concept for scraping menu elements from Windows Notepad (File, Edit, View menus) using UI automation. This POC generates structured data that can be used for Java automation tests.

## Purpose

This tool automates Notepad and extracts menu structure information including:
- Menu item names
- Enabled/disabled states
- Menu hierarchy
- Automation IDs

The output is formatted for easy integration into Java automation test frameworks.

## Requirements

- Windows OS
- Python 3.7+
- Administrator privileges (recommended for UI automation)

## Installation

1. Install Python dependencies:
```powershell
pip install -r requirements.txt
```

## Usage

Run the scraper:
```powershell
python notepad_menu_scraper.py
```

The script will:
1. Launch Notepad automatically
2. Scrape File, Edit, and View menus
3. Generate two output files:
   - `notepad_menus.json` - Complete menu data in JSON format
   - `NotepadMenuConstants.java` - Java constants class for test automation

## Output Files

### notepad_menus.json
Contains structured menu data:
```json
{
  "File": [
    {
      "index": 0,
      "name": "New",
      "enabled": true,
      "automation_id": "4",
      "control_type": "MenuItem",
      "is_separator": false,
      "has_submenu": false
    }
  ]
}
```

### NotepadMenuConstants.java
Java constants file ready for your automation tests:
```java
public class NotepadMenuConstants {
    public static final String MENU_FILE = "File";
    public static final String FILE_NEW = "New";
    public static final String FILE_OPEN = "Open...";
    // ... more constants
}
```

## Using in Java Automation Tests

1. Copy `NotepadMenuConstants.java` to your Java test project
2. Import and use the constants in your tests:

```java
import com.winmagic.automation.constants.NotepadMenuConstants;

// Example usage with your automation framework
driver.findElement(By.name(NotepadMenuConstants.MENU_FILE)).click();
driver.findElement(By.name(NotepadMenuConstants.FILE_NEW)).click();
```

## Features

- ✅ Automatic Notepad launch and closure
- ✅ Scrapes File, Edit, and View menus
- ✅ Detects enabled/disabled menu items
- ✅ Identifies menu separators
- ✅ Detects submenus
- ✅ Generates JSON output for analysis
- ✅ Generates Java constants for test automation
- ✅ Clean error handling and logging

## Troubleshooting

**Issue**: Script fails with "Element not found"
- **Solution**: Ensure Notepad is not already running. Close all Notepad instances and try again.

**Issue**: Permission errors
- **Solution**: Run PowerShell as Administrator

**Issue**: Import errors
- **Solution**: Make sure all dependencies are installed: `pip install -r requirements.txt`

## Technical Details

- Uses `pywinauto` with UIA (UI Automation) backend
- Compatible with Windows 10/11 Notepad
- Non-invasive scraping (doesn't modify Notepad state)
- Automatically handles menu popups and cleanup

## Future Enhancements

Potential extensions for this POC:
- Scrape additional menus (Format, Help)
- Capture keyboard shortcuts
- Extract submenu items recursively
- Support for multiple applications
- Generate test data for other frameworks (Selenium, Playwright, etc.)

## License

This is a proof-of-concept for internal use.
