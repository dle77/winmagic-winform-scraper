"""
Notepad Menu Scraper POC
Scrapes menu elements from Notepad's File, Edit, and View menus
using pywinauto for Windows automation.
"""

from pywinauto import Application
from pywinauto.findwindows import ElementNotFoundError
import time
import json


class NotepadMenuScraper:
    def __init__(self):
        self.app = None
        self.notepad = None
        self.menu_data = {}
    
    def launch_notepad(self):
        """Launch Notepad application"""
        try:
            print("Launching Notepad...")
            # Start without waiting for idle (Windows 11 Notepad issue)
            self.app = Application(backend="uia").start("notepad.exe", wait_for_idle=False)
            time.sleep(4)  # Give Notepad more time to fully initialize
            
            # Try multiple approaches to connect to the window
            attempts = 0
            max_attempts = 3
            
            while attempts < max_attempts:
                try:
                    # Try connecting to Notepad
                    self.app.connect(path="notepad.exe")
                    self.notepad = self.app.top_window()
                    print(f"Connected to window: {self.notepad.window_text()}")
                    print("Notepad launched successfully!")
                    return True
                except:
                    attempts += 1
                    if attempts < max_attempts:
                        print(f"Connection attempt {attempts} failed, retrying...")
                        time.sleep(2)
                    else:
                        raise
            
            return False
        except Exception as e:
            print(f"Error launching Notepad: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def scrape_menu_items(self, menu_name):
        """
        Scrape menu items from a specific menu
        
        Args:
            menu_name: Name of the menu (e.g., 'File', 'Edit', 'View')
        
        Returns:
            List of menu item dictionaries
        """
        menu_items = []
        
        try:
            print(f"\nScraping '{menu_name}' menu...")
            
            # Ensure we have the window reference
            if not self.notepad:
                print("Error: Notepad window not available")
                return menu_items
            
            # Access the menu bar - use found_index to specify which one (Windows 11 may have multiple)
            menu_bar = self.notepad.child_window(control_type="MenuBar", found_index=0)
            
            # Click on the specific menu
            menu = menu_bar.child_window(title=menu_name, control_type="MenuItem")
            menu.click_input()
            time.sleep(0.7)  # Wait for menu to expand
            
            # Get the menu popup
            menu_popup = self.notepad.child_window(control_type="Menu", found_index=0)
            
            # Get all menu items
            items = menu_popup.children(control_type="MenuItem")
            
            for idx, item in enumerate(items):
                try:
                    item_info = {
                        'index': idx,
                        'name': item.window_text(),
                        'enabled': item.is_enabled(),
                        'automation_id': item.automation_id() if hasattr(item, 'automation_id') else None,
                        'control_type': 'MenuItem',
                        'is_separator': item.window_text() == ''
                    }
                    
                    # Check if item has submenu
                    try:
                        has_submenu = len(item.children()) > 0
                        item_info['has_submenu'] = has_submenu
                    except:
                        item_info['has_submenu'] = False
                    
                    menu_items.append(item_info)
                    print(f"  [{idx}] {item_info['name'] if item_info['name'] else '[Separator]'}")
                    
                except Exception as e:
                    print(f"  Error reading item {idx}: {e}")
            
            # Press Escape to close the menu
            self.notepad.type_keys("{ESC}")
            time.sleep(0.3)
            
        except Exception as e:
            print(f"Error scraping '{menu_name}' menu: {e}")
            import traceback
            traceback.print_exc()
            # Try to close any open menu
            try:
                self.notepad.type_keys("{ESC}")
            except:
                pass
        
        return menu_items
    
    def scrape_all_menus(self):
        """Scrape File, Edit, and View menus"""
        menus_to_scrape = ['File', 'Edit', 'View']
        
        for menu_name in menus_to_scrape:
            items = self.scrape_menu_items(menu_name)
            self.menu_data[menu_name] = items
        
        return self.menu_data
    
    def save_to_json(self, filename='notepad_menus.json'):
        """Save scraped menu data to JSON file"""
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.menu_data, f, indent=2, ensure_ascii=False)
            print(f"\n✓ Menu data saved to: {filename}")
            return True
        except Exception as e:
            print(f"Error saving to JSON: {e}")
            return False
    
    def save_to_java_constants(self, filename='NotepadMenuConstants.java'):
        """
        Generate a Java constants file for test automation
        """
        try:
            java_code = "package com.winmagic.automation.constants;\n\n"
            java_code += "/**\n"
            java_code += " * Notepad Menu Constants\n"
            java_code += " * Generated from Python scraper POC\n"
            java_code += " * Use these constants in your Java automation tests\n"
            java_code += " */\n"
            java_code += "public class NotepadMenuConstants {\n\n"
            
            for menu_name, items in self.menu_data.items():
                java_code += f"    // {menu_name} Menu\n"
                java_code += f"    public static final String MENU_{menu_name.upper()} = \"{menu_name}\";\n\n"
                
                for item in items:
                    if item['name'] and not item['is_separator']:
                        # Create a valid Java constant name
                        const_name = item['name'].replace('&', '').replace('...', '').replace(' ', '_').upper()
                        const_name = ''.join(c if c.isalnum() or c == '_' else '_' for c in const_name)
                        java_code += f"    public static final String {menu_name.upper()}_{const_name} = \"{item['name']}\";\n"
                
                java_code += "\n"
            
            java_code += "}\n"
            
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(java_code)
            
            print(f"✓ Java constants file saved to: {filename}")
            return True
        except Exception as e:
            print(f"Error generating Java constants: {e}")
            return False
    
    def close_notepad(self):
        """Close Notepad without saving"""
        try:
            if self.notepad:
                print("\nClosing Notepad...")
                self.notepad.close()
                time.sleep(0.5)
                
                # Handle "Do you want to save" dialog if it appears
                try:
                    # Look for any window with a "Don't Save" or "Don't save" button
                    windows = self.app.windows()
                    for win in windows:
                        try:
                            dont_save_btn = win.child_window(title_re=".*[Dd]on't [Ss]ave.*", control_type="Button")
                            dont_save_btn.click()
                            break
                        except:
                            pass
                except:
                    pass
                
            print("Notepad closed successfully!")
        except Exception as e:
            print(f"Error closing Notepad: {e}")
    
    def print_summary(self):
        """Print a summary of scraped data"""
        print("\n" + "="*60)
        print("SCRAPING SUMMARY")
        print("="*60)
        
        for menu_name, items in self.menu_data.items():
            print(f"\n{menu_name} Menu: {len(items)} items")
            for item in items:
                status = "✓" if item['enabled'] else "✗"
                separator = "[SEPARATOR]" if item['is_separator'] else ""
                submenu = "→" if item.get('has_submenu', False) else ""
                print(f"  {status} {item['name'] or separator} {submenu}")


def main():
    print("="*60)
    print("Notepad Menu Scraper POC")
    print("="*60)
    
    scraper = NotepadMenuScraper()
    
    try:
        # Launch Notepad
        if not scraper.launch_notepad():
            return
        
        # Scrape menus
        scraper.scrape_all_menus()
        
        # Print summary
        scraper.print_summary()
        
        # Save results
        scraper.save_to_json('notepad_menus.json')
        scraper.save_to_java_constants('NotepadMenuConstants.java')
        
        print("\n" + "="*60)
        print("Scraping completed successfully!")
        print("="*60)
        
    except Exception as e:
        print(f"\nUnexpected error: {e}")
    
    finally:
        # Close Notepad
        scraper.close_notepad()


if __name__ == "__main__":
    main()
