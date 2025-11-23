import sys
import time
import psutil

DELTA = 30
ALPHA = {
    'A': {'A': 0, 'C': 110, 'G': 48, 'T': 94},
    'C': {'A': 110, 'C': 0, 'G': 118, 'T': 48},
    'G': {'A': 48, 'C': 118, 'G': 0, 'T': 110},
    'T': {'A': 94, 'C': 48, 'G': 110, 'T': 0}
}

def process_memory():
    process = psutil.Process()
    memory_info = process.memory_info()
    memory_consumed = int(memory_info.rss / 1024)
    return memory_consumed

def generate_final_string(base_str, indices):

    current_str = base_str
    for index in indices:
        idx = int(index)
        current_str = current_str[:idx+1] + current_str + current_str[idx+1:]
    return current_str

def parse_input_file(file_path):
    try:
        with open(file_path, 'r') as f:
            lines = [line.strip() for line in f if line.strip()]
        if not lines: return None, None

        s0 = lines[0]
        s_indices = []
        curr = 1
        while curr < len(lines) and lines[curr].lstrip('-').isdigit():
            s_indices.append(int(lines[curr]))
            curr += 1
            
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


def get_cost(x, y):
    return ALPHA[x][y]

def space_efficient_score(s1, s2):

    m, n = len(s1), len(s2)
    
    prev = [j * DELTA for j in range(n + 1)]
    curr = [0] * (n + 1)
    
    for i in range(1, m + 1):
        curr[0] = i * DELTA
        for j in range(1, n + 1):
            match = prev[j-1] + get_cost(s1[i-1], s2[j-1])
            delete = prev[j] + DELTA 
            insert = curr[j-1] + DELTA 
            curr[j] = min(match, delete, insert)
        prev = list(curr)      
    return prev

def divide_and_conquer_alignment(s1, s2):

    m, n = len(s1), len(s2)
    
    if m == 0:
        return n * DELTA, '_' * n, s2
    if n == 0:
        return m * DELTA, s1, '_' * m
        
    if m == 1:
        cost_match = get_cost(s1[0], s2[0]) 
        min_cost = cost_match + (n-1) * DELTA
        align1 = s1[0] + '_' * (n-1)
        align2 = s2
        
        for k in range(n):
            curr_cost = k * DELTA + get_cost(s1[0], s2[k]) + (n - 1 - k) * DELTA
            if curr_cost < min_cost:
                min_cost = curr_cost
                align1 = '_' * k + s1[0] + '_' * (n - 1 - k)
                align2 = s2
        
        gap_cost = (n * DELTA) + DELTA
        if gap_cost < min_cost:
            min_cost = gap_cost
            align1 = s1 + '_' * n
            align2 = '_' + s2
            
        return min_cost, align1, align2

    x_mid = m // 2
    score_left = space_efficient_score(s1[:x_mid], s2)
    score_right = space_efficient_score(s1[x_mid:][::-1], s2[::-1])
    score_right = score_right[::-1]
    
    min_c = float('inf')
    split_idx = -1
    
    for k in range(n + 1):
        total = score_left[k] + score_right[k]
        if total < min_c:
            min_c = total
            split_idx = k          

    cost1, a1_left, a2_left = divide_and_conquer_alignment(s1[:x_mid], s2[:split_idx])
    cost2, a1_right, a2_right = divide_and_conquer_alignment(s1[x_mid:], s2[split_idx:])
    
    return cost1 + cost2, a1_left + a1_right, a2_left + a2_right


if __name__ == "__main__":
    if len(sys.argv) != 3:
        print("Usage: python3 efficient.py <input_file> <output_file>")
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = sys.argv[2]

    s1, s2 = parse_input_file(input_path)
    
    before_mem = process_memory()
    
    start_time = time.time()
    
    min_cost, aligned_s1, aligned_s2 = divide_and_conquer_alignment(s1, s2)
    
    end_time = time.time()
    
    after_mem = process_memory()
    
    time_taken_ms = (end_time - start_time) * 1000
    memory_used_kb = after_mem - before_mem

    with open(output_path, 'w') as f:
        f.write(f"{min_cost}\n")
        f.write(f"{aligned_s1}\n")
        f.write(f"{aligned_s2}\n")
        f.write(f"{time_taken_ms}\n")
        f.write(f"{str(memory_used_kb)}\n")