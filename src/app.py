from flask import Flask, render_template, request, jsonify
from pathlib import Path
import re
import time

from dna_utils import validate_dna_sequence, dna_to_timeseries, load_database_sequences
from dtw_algorithms import calculate_dtw_distances, calculate_dtw_distances_custom

app = Flask(__name__)

SEQUENCES_DIR = 'sequences'

# default weights for DNA bases
DEFAULT_WEIGHTS = {
    'A': 1,
    'C': 2,
    'G': -2,
    'T': -1
}


@app.route('/')
def index():
    # counting saved sequences
    seq_count = len(list(Path(SEQUENCES_DIR).glob('*.txt')))
    return render_template('index.html', seq_count=seq_count)


@app.route('/results')
def results():
    return render_template('results.html')


@app.route('/analyze', methods=['POST'])
def analyze():
    # get input sequence (from text or file)
    input_sequence = request.form.get('sequence', '').strip()
    # check if file was uploaded
    if 'sequence_file' in request.files:
        file = request.files['sequence_file']
        if file.filename:
            input_sequence = file.read().decode('utf-8').strip()

    input_sequence= re.sub(r'\s+', '', input_sequence.upper())

    # validate DNA sequence
    is_valid, error_message = validate_dna_sequence(input_sequence)
    if not is_valid:
        return jsonify({'error': error_message}), 400
    
    # get weights from form
    try:
        weights = {
            'A': float(request.form.get('weight_a', DEFAULT_WEIGHTS['A'])),
            'C': float(request.form.get('weight_c', DEFAULT_WEIGHTS['C'])),
            'G': float(request.form.get('weight_g', DEFAULT_WEIGHTS['G'])),
            'T': float(request.form.get('weight_t', DEFAULT_WEIGHTS['T']))
        }
        dtw_window = request.form.get('dtw_window', None)
        if dtw_window:
            dtw_window = int(dtw_window)
            if dtw_window < 0:
                return jsonify({'error': 'DTW window parametr musí být nezáporný'}), 400
        
        # get DTW method choice
        dtw_method = request.form.get('dtw_method', 'library')
    except ValueError:
        return jsonify({'error': 'Neplatné hodnoty vah nebo okna'}), 400
    # convert input sequence to time series
    input_timeseries = dna_to_timeseries(input_sequence, weights)

    # load database sequences and convert to time series
    db_sequences = load_database_sequences(SEQUENCES_DIR)
    db_timeseries = {}
    for filename, sequence in db_sequences.items():
        db_timeseries[filename] = dna_to_timeseries(sequence, weights)

    # calculate DTW distances using selected method
    print(f"Starting DTW calculation for {len(db_timeseries)} sequences")
    print(f"Method: {dtw_method}")
    print(f"Window: {dtw_window}")
    print(f"{'='*60}")
    
    start_time = time.time()
    
    if dtw_method == 'custom':
        similar_sequences = calculate_dtw_distances_custom(input_timeseries, db_timeseries, window=dtw_window)
    else:
        similar_sequences = calculate_dtw_distances(input_timeseries, db_timeseries, window=dtw_window)
    
    elapsed_time = time.time() - start_time
    
    print(f"DTW calculation completed in {elapsed_time:.4f} seconds")

    result = {
        'input_sequence': input_sequence,
        'input_length': len(input_sequence),
        'input_timeseries': input_timeseries,
        'weights': weights,
        'dtw_window': dtw_window,
        'dtw_method': dtw_method,
        'database_count': len(db_sequences),
        'all_sequences': similar_sequences
    }
    return jsonify(result)


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
