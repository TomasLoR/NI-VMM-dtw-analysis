
import ftplib
import os

# config
FTP_HOST = 'ftp.ncbi.nlm.nih.gov'
FTP_PATH = '/genomes/archive/old_genbank/Bacteria/'
DATA_DIR = 'data'
MAX_DOWNLOADS = 100

os.makedirs(DATA_DIR, exist_ok=True)

print("Connecting to NCBI FTP server")
ftp = ftplib.FTP(FTP_HOST)
ftp.login()
ftp.cwd(FTP_PATH)

print("Listing bacterial genomes")
items = ftp.nlst()
print(f"Found {len(items)} items.")

downloaded = 0
for item in items:
    if downloaded >= MAX_DOWNLOADS:
        break
    
    try:
        # trying to enter the directory
        ftp.cwd(item)
        
        # looking for .ffn files
        files = ftp.nlst()
        ffn_files = [f for f in files if f.endswith('.ffn')]

        if ffn_files:
            ffn_file = ffn_files[0]
            output_path = os.path.join(DATA_DIR, f"{item}.ffn")

            print(f"Downloading {item}/{ffn_file}...")

            with open(output_path, 'wb') as f:
                ftp.retrbinary(f'RETR {ffn_file}', f.write)

            print(f"Saved to {output_path}")
            downloaded += 1

        # returning to parent directory
        ftp.cwd('..')
        
    except Exception as e:
        # skipping if not a directory or error
        try:
            ftp.cwd(FTP_PATH)
        except:
            pass
        continue

ftp.quit()
print(f"\nDownloaded {downloaded} files to {DATA_DIR}/")
