import os
import random
from pathlib import Path

DATA_DIR = 'data'
SEQUENCES_DIR = 'sequences'

def parse_all_sequences(file_path):
    sequences = []
    
    with open(file_path, 'r') as f:
        current_id = None
        current_desc = None
        current_seq = []
        
        for line in f:
            line = line.strip()
            
            if line.startswith('>'):
                # save previous sequence
                if current_id:
                    sequences.append((current_id, current_desc, ''.join(current_seq)))
                
                # parsing header
                header = line[1:]
                parts = header.split(' ', 1)
                current_id = parts[0]
                current_desc = parts[1] if len(parts) > 1 else ''
                current_seq = []
            else:
                current_seq.append(line)
        
        # last sequence 
        if current_id:
            sequences.append((current_id, current_desc, ''.join(current_seq)))
    
    return sequences


os.makedirs(SEQUENCES_DIR, exist_ok=True)

# parsing all .ffn files in data directory
ffn_files = list(Path(DATA_DIR).glob('*.ffn'))

print(f"Found {len(ffn_files)} .ffn files\n")
print(f"Extracting one random sequence from each file\n")

total_saved = 0

for file_idx, ffn_file in enumerate(ffn_files, 1):
    print(f"[{file_idx}/{len(ffn_files)}] Processing {ffn_file.name}...")
    
    # get base name without extension
    base_name = ffn_file.stem

    # parsing all sequences from the file
    all_sequences = parse_all_sequences(ffn_file)
    
    if all_sequences:
        # randomly select one sequence
        random_sequence = random.choice(all_sequences)
        seq_id, desc, seq = random_sequence

        # create filename: basename.txt
        output_filename = f"{base_name}.txt"
        output_path = os.path.join(SEQUENCES_DIR, output_filename)

        with open(output_path, 'w') as f:
            f.write(seq)
        
        total_saved += 1
        print(f"Found {len(all_sequences)} sequences, randomly selected one ({len(seq)} bases)")
    else:
        print(f"No sequences found")

print(f"\nSuccessfully saved {total_saved} sequences to '{SEQUENCES_DIR}/' directory")
