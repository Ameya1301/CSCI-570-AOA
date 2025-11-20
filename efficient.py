import sys
import time
import psutil

# --- CONSTANTS ---
DELTA = 30
ALPHA = {
    'A': {'A': 0, 'C': 110, 'G': 48, 'T': 94},
    'C': {'A': 110, 'C': 0, 'G': 118, 'T': 48},
    'G': {'A': 48, 'C': 118, 'G': 0, 'T': 110},
    'T': {'A': 94, 'C': 48, 'G': 110, 'T': 0}
}

# --- MEMORY TRACKING ---
def process_memory():
    process = psutil.Process()
    memory_info = process.memory_info()
    # RSS (Resident Set Size) is the non-swapped physical memory a process has used.
    memory_consumed = int(memory_info.rss / 1024) # Convert to KB
    return memory_consumed

# --- STRING GENERATION ---
def generate_final_string(base_str, indices):
    """
    Generates the actual string from the base string and insertion indices.
    """
    current_str = base_str
    for index in indices:
        idx = int(index)
        # Insert copy of current_str after index idx
        current_str = current_str[:idx+1] + current_str + current_str[idx+1:]
    return current_str

def parse_input_file(file_path):
    """
    Reads the input file and generates the two strings s1 and s2.
    """
    try:
        with open(file_path, 'r') as f:
            lines = [line.strip() for line in f if line.strip()]
        if not lines: return None, None

        # Parse String 1
        s0 = lines[0]
        s_indices = []
        curr = 1
        while curr < len(lines) and lines[curr].lstrip('-').isdigit():
            s_indices.append(int(lines[curr]))
            curr += 1
            
        # Parse String 2
        if curr < len(lines):
            t0 = lines[curr]
            curr += 1
            t_indices = []
            while curr < len(lines) and lines[curr].lstrip('-').isdigit():
                t_indices.append(int(lines[curr]))
                curr += 1
        else:
            t0, t_indices = "", []

        return generate_final_string(s0, s_indices), generate_final_string(t0, t_indices)
    except FileNotFoundError:
        print("Error: File not found")
        sys.exit(1)

# --- EFFICIENT ALGORITHM (Hirschberg's) ---

def get_cost(x, y):
    return ALPHA[x][y]

def space_efficient_score(s1, s2):
    """
    Computes the last row of the DP matrix using only O(min(m,n)) space.
    Used by the divide step to find the optimal split point.
    """
    m, n = len(s1), len(s2)
    
    # Previous row (initialized with gap penalties)
    # prev[j] represents cost of aligning s1 (empty) with s2[:j]
    prev = [j * DELTA for j in range(n + 1)]
    curr = [0] * (n + 1)
    
    for i in range(1, m + 1):
        curr[0] = i * DELTA
        for j in range(1, n + 1):
            match = prev[j-1] + get_cost(s1[i-1], s2[j-1])
            delete = prev[j] + DELTA  # Gap in s2 (deletion from s1)
            insert = curr[j-1] + DELTA  # Gap in s1 (insertion into s1)
            curr[j] = min(match, delete, insert)
        
        # Update prev row for next iteration
        prev = list(curr)
        
    return prev

def divide_and_conquer_alignment(s1, s2):
    """
    Recursive Hirschberg's Algorithm.
    Returns (cost, aligned_s1, aligned_s2)
    """
    m, n = len(s1), len(s2)
    
    # --- Base Cases ---
    if m == 0:
        return n * DELTA, '_' * n, s2
    if n == 0:
        return m * DELTA, s1, '_' * m
        
    # Optimization: Handle m=1 explicitly to avoid deep recursion for single char
    if m == 1:
        cost_match = get_cost(s1[0], s2[0]) 
        # Initialize minimum cost assuming s1[0] matches s2[0] directly
        min_cost = cost_match + (n-1) * DELTA
        align1 = s1[0] + '_' * (n-1)
        align2 = s2
        
        # Check if aligning s1[0] with s2[k] is better
        for k in range(n):
            # Cost = Gaps before + Match cost + Gaps after
            curr_cost = k * DELTA + get_cost(s1[0], s2[k]) + (n - 1 - k) * DELTA
            if curr_cost < min_cost:
                min_cost = curr_cost
                align1 = '_' * k + s1[0] + '_' * (n - 1 - k)
                align2 = s2
        
        # Check if aligning s1[0] with a gap is better
        gap_cost = (n * DELTA) + DELTA
        if gap_cost < min_cost:
            min_cost = gap_cost
            align1 = s1 + '_' * n
            align2 = '_' + s2
            
        return min_cost, align1, align2

    # --- Divide ---
    x_mid = m // 2
    
    # Calculate scores for the left half (Forward DP)
    score_left = space_efficient_score(s1[:x_mid], s2)
    
    # Calculate scores for the right half (Backward DP)
    # We reverse strings to simulate doing DP from the bottom-right corner
    score_right = space_efficient_score(s1[x_mid:][::-1], s2[::-1])
    
    # --- Combine ---
    # Find the split point 'k' in s2 that minimizes the sum of left and right scores
    # Note: score_right was computed on reversed strings. 
    # score_right[k] corresponds to the cost of suffix of length k.
    # We need to reverse it back to align with indices 0..n
    score_right = score_right[::-1]
    
    min_c = float('inf')
    split_idx = -1
    
    for k in range(n + 1):
        total = score_left[k] + score_right[k]
        if total < min_c:
            min_c = total
            split_idx = k
            
    # --- Conquer (Recursion) ---
    cost1, a1_left, a2_left = divide_and_conquer_alignment(s1[:x_mid], s2[:split_idx])
    cost2, a1_right, a2_right = divide_and_conquer_alignment(s1[x_mid:], s2[split_idx:])
    
    return cost1 + cost2, a1_left + a1_right, a2_left + a2_right

# --- MAIN EXECUTION ---
if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python3 efficient.py <input_file> <output_file>")
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = sys.argv[2]

    s1, s2 = parse_input_file(input_path)
    
    # 1. Measure Memory Before
    before_mem = process_memory()
    
    # 2. Measure Time
    start_time = time.time()
    
    min_cost, aligned_s1, aligned_s2 = divide_and_conquer_alignment(s1, s2)
    
    end_time = time.time()
    
    # 3. Measure Memory After
    after_mem = process_memory()
    
    time_taken_ms = (end_time - start_time) * 1000
    memory_used_kb = after_mem - before_mem

    # Write Output
    with open(output_path, 'w') as f:
        f.write(f"{min_cost}\n")
        f.write(f"{aligned_s1}\n")
        f.write(f"{aligned_s2}\n")
        f.write(f"{time_taken_ms}\n")
        f.write(f"{str(memory_used_kb)}\n")