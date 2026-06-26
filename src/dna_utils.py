from pathlib import Path


def validate_dna_sequence(sequence):
    if not sequence:
        return False, "Sequence is empty"

    # check for valid DNA bases
    valid_bases = set('ACGT')
    sequence_bases = set(sequence)
    invalid_bases = sequence_bases - valid_bases
    
    if invalid_bases:
        return False, f"Sequence contains invalid characters: {', '.join(sorted(invalid_bases))}"
    
    return True, None


def dna_to_timeseries(sequence, weights):
    timeseries = [0]
    
    for base in sequence.upper():
        if base in weights:
            timeseries.append(timeseries[-1] + weights[base])
    
    return timeseries


def load_database_sequences(sequences_dir='sequences'):
    sequences = {}
    sequences_path = Path(sequences_dir)
    
    for seq_file in sequences_path.glob('*.txt'):
        with open(seq_file, 'r') as f:
            sequences[seq_file.name] = f.read().strip()
    
    return sequences
