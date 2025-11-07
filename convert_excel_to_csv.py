import pandas as pd
import os

def convert_excel_to_csv():
    try:
        # Print current working directory
        current_dir = os.getcwd()
        print(f"Current working directory: {current_dir}")

        # Check if the Excel file exists
        excel_file = "cos AI.xlsx"
        if not os.path.exists(excel_file):
            print(f"Error: {excel_file} not found in current directory")
            print("Current directory contents:")
            for item in os.listdir("."):
                print(f"  {item}")
            return

        print(f"Reading {excel_file}...")

        # Read the Excel file using openpyxl engine
        df = pd.read_excel(excel_file, engine='openpyxl')

        print(f'Successfully read Excel file!')
        print(f'Shape: {df.shape[0]} rows, {df.shape[1]} columns')
        print('\nFirst few rows:')
        print(df.head())
        print('\nColumn names:')
        print(list(df.columns))

        # Check write permissions
        print(f"\nChecking write permissions...")
        try:
            test_file = "test_write.txt"
            with open(test_file, 'w') as f:
                f.write("test")
            os.remove(test_file)
            print("Write permissions OK")
        except Exception as perm_error:
            print(f"Write permission error: {perm_error}")

        # Try to save CSV with different approaches
        try:
            # Method 1: Use StringIO and manual file writing
            from io import StringIO
            csv_buffer = StringIO()
            df.to_csv(csv_buffer, index=False)
            csv_content = csv_buffer.getvalue()

            # Try saving to different locations
            import tempfile
            temp_dir = tempfile.gettempdir()
            print(f"Temp directory: {temp_dir}")

            # Try temp directory first
            temp_csv_file = os.path.join(temp_dir, "cos_AI.csv")
            print(f"\nTrying to save to temp directory: {temp_csv_file}")
            with open(temp_csv_file, 'w', encoding='utf-8') as f:
                f.write(csv_content)
            print(f'Successfully saved to {temp_csv_file}')

            # Try to copy to current directory
            import shutil
            try:
                shutil.copy2(temp_csv_file, "cos_AI.csv")
                print("Successfully copied to current directory as cos_AI.csv")
                shutil.copy2(temp_csv_file, "cos AI.csv")
                print("Successfully copied to current directory as 'cos AI.csv'")
            except Exception as copy_error:
                print(f"Could not copy to current directory: {copy_error}")
                print(f"File is available at: {temp_csv_file}")

        except Exception as save_error:
            print(f"Error saving CSV: {save_error}")
            print("Printing CSV content to console instead:")
            print("=" * 50)
            print(df.to_csv(index=False))
            print("=" * 50)

    except Exception as e:
        print(f'Error: {e}')
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    convert_excel_to_csv()
