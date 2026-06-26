import numpy as np
from dtaidistance import dtw


def _handle_dtw_edge_cases(s1, s2):
    n, m = len(s1), len(s2)
    
    # handling both sequences empty
    if n == 0 and m == 0:
        return 0.0, []
    
    # handling first sequence empty - vertical path (all elements from s2)
    if n == 0:
        dist = float(np.sum(np.abs(s2)))
        path = [[0, j] for j in range(m)]
        return dist, path
    
    # handling second sequence empty - horizontal path (all elements from s1)
    if m == 0:
        dist = float(np.sum(np.abs(s1)))
        path = [[i, 0] for i in range(n)]
        return dist, path
    
    return None


def calculate_dtw_custom(series1, series2, window=None):
    # converting to numpy arrays
    s1 = np.asarray(series1, dtype=float)
    s2 = np.asarray(series2, dtype=float)

    # handling edge cases where one or both sequences are empty
    edge_case = _handle_dtw_edge_cases(s1, s2)
    if edge_case is not None:
        return edge_case

    n, m = len(s1), len(s2)

    # interpreting window parameter
    if window is None or window == 0:
        # allowing full matrix
        window = max(n, m)
    else:
        # adapting window size to ensure endpoint (n, m) is reachable
        # for sequences of different lengths, window must be at least |n - m|
        window = max(window, abs(n - m))

    # using (n+1) x (m+1) matrix with infinities
    #  index (i+1, j+1) corresponds to aligning between s1[i] and s2[j].
    INF = float("inf")
    dtw_matrix = np.full((n + 1, m + 1), INF, dtype=float)
    dtw_matrix[0, 0] = 0.0

    # storing predecessor indices [i, j] for each cell for traceback
    predecessors = -np.ones((n + 1, m + 1, 2), dtype=int)

    for i in range(1, n + 1):
        # applying sakoe-chiba band around the index diagonal: |i - j| <= window
        j_start = max(1, i - window)
        j_end = min(m, i + window)
        for j in range(j_start, j_end + 1):
            cost = abs(s1[i - 1] - s2[j - 1])

            # considering candidates: insertion (i-1, j), deletion (i, j-1), match (i-1, j-1)
            options = (
                dtw_matrix[i - 1, j],     # insertion
                dtw_matrix[i, j - 1],     # deletion
                dtw_matrix[i - 1, j - 1], # match
            )
            min_prev = min(options)
            dtw_matrix[i, j] = cost + min_prev

            # storing predecessor
            if min_prev == options[2]:  # match
                predecessors[i, j] = [i - 1, j - 1]
            elif min_prev == options[0]:  # insertion (from i-1, j)
                predecessors[i, j] = [i - 1, j]
            else:  # deletion (from i, j-1)
                predecessors[i, j] = [i, j - 1]

    # final distance
    distance = float(dtw_matrix[n, m])

    # tracing back to recover path from (n, m) to (0, 0)
    path = []
    i, j = n, m
    while i > 0 and j > 0:
        path.append([i - 1, j - 1])
        pi, pj = predecessors[i, j]
        i, j = int(pi), int(pj) # converting to int because of int64 json issue

    path.reverse()
    return distance, path


def calculate_dtw_distances_custom(input_timeseries, db_timeseries, window=None):
    distances = []
    
    for filename, timeseries in db_timeseries.items():
        # calculating dtw distance using custom implementation
        distance, warping_path = calculate_dtw_custom(input_timeseries, timeseries, window=window)
        
        distances.append({
            'filename': filename,
            'distance': float(distance),
            'timeseries': timeseries,
            'warping_path': warping_path
        })
    
    distances.sort(key=lambda x: x['distance'])
    return distances


def calculate_dtw_distances(input_timeseries, db_timeseries, window=None):
    distances = []
    input_array = np.array(input_timeseries, dtype=np.float64)
    if window is not None and window != 0:
        print(f"Using library DTW with window: {window}")
    
    for filename, timeseries in db_timeseries.items():
        db_array = np.array(timeseries, dtype=np.float64)
        # calculating dtw distance using dtaidistance with window parameter
        distance = dtw.distance_fast(input_array, db_array, window=window)
        path = dtw.warping_path_fast(input_array, db_array, window=window)
        
        # converting path to list of [input_idx, db_idx] pairs
        warping_path = [[int(p[0]), int(p[1])] for p in path]
        
        distances.append({
            'filename': filename,
            'distance': distance,
            'timeseries': timeseries,
            'warping_path': warping_path
        })
    distances.sort(key=lambda x: x['distance'])
    return distances
