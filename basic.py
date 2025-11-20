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
    memory_consumed = int(memory_info.rss / 1024)  # In KB
    return memory_consumed

# --- STRING GENERATION ---
def generate_final_string(base_str, indices):
    current_str = base_str
    for index in indices:
        idx = int(index)
        # Insert copy of current_str after index idx
        # Logic: Left part (0 to idx) + COPY + Right part (idx+1 to end)
        current_str = current_str[:idx+1] + current_str + current_str[idx+1:]
    return current_str

def parse_input_file(file_path):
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
            t0 = ""
            t_indices = []

        return generate_final_string(s0, s_indices), generate_final_string(t0, t_indices)
    except FileNotFoundError:
        print("Error: File not found")
        sys.exit(1)

# --- BASIC DP ALGORITHM ---
def basic_alignment(s1, s2):
    m, n = len(s1), len(s2)
    
    # DP Initialization
    # dp[i][j] stores the minimum cost to align s1[:i] and s2[:j]
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    
    for i in range(1, m + 1):
        dp[i][0] = i * DELTA
    for j in range(1, n + 1):
        dp[0][j] = j * DELTA
        
    # Fill DP Table
    for i in range(1, m + 1):
        for j in range(1, n + 1):
            cost_match = ALPHA[s1[i-1]][s2[j-1]]
            dp[i][j] = min(
                dp[i-1][j-1] + cost_match,  # Mismatch/Match
                dp[i-1][j] + DELTA,         # Gap in s2 (Deletion from s1)
                dp[i][j-1] + DELTA          # Gap in s1 (Insertion into s1)
            )
            
    # Backtracking to find the alignment string
    align1, align2 = [], []
    i, j = m, n
    
    while i > 0 or j > 0:
        # If we came from diagonal
        if i > 0 and j > 0 and dp[i][j] == dp[i-1][j-1] + ALPHA[s1[i-1]][s2[j-1]]:
            align1.append(s1[i-1])
            align2.append(s2[j-1])
            i -= 1
            j -= 1
        # If we came from top (Gap in s2)
        elif i > 0 and dp[i][j] == dp[i-1][j] + DELTA:
            align1.append(s1[i-1])
            align2.append('_')
            i -= 1
        # If we came from left (Gap in s1)
        else:
            align1.append('_')
            align2.append(s2[j-1])
            j -= 1
            
    return dp[m][n], "".join(align1[::-1]), "".join(align2[::-1])

# --- MAIN ---
if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python3 basic.py <input_file> <output_file>")
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = sys.argv[2]

    s1, s2 = parse_input_file(input_path)
    
    # Measure Memory Before
    before_mem = process_memory()
    
    # Measure Time
    start_time = time.time()
    
    min_cost, aligned_s1, aligned_s2 = basic_alignment(s1, s2)
    
    end_time = time.time()
    
    # Measure Memory After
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

