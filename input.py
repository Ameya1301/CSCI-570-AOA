import sys

def generate_final_string(base_str, indices):
    """
    Generates the final string based on the iterative insertion logic.
    
    Logic:
    In each step, take the current string and insert a copy of itself
    AFTER the specified index.
    
    Formula: new_str = current_str[0...index] + current_str + current_str[index+1...]
    """
    current_str = base_str
    
    for i, index in enumerate(indices):
        try:
            idx = int(index)
            # Python slicing: [:idx+1] includes the character at the index
            # This effectively inserts the copy 'after' the given index.
            left_part = current_str[:idx+1]
            right_part = current_str[idx+1:]
            
            current_str = left_part + current_str + right_part
            
        except IndexError:
            print(f"Error: Index {idx} is out of bounds for step {i+1}.")
            return None
            
    return current_str

def parse_input_file(file_path):
    try:
        with open(file_path, 'r') as f:
            # Read all non-empty lines and strip whitespace
            lines = [line.strip() for line in f if line.strip()]
            
        if not lines:
            print("Error: File is empty.")
            return

        # --- Parse String 1 ---
        # The first line is the base string for s
        s0 = lines[0]
        s_indices = []
        
        curr_line_idx = 1
        
        # Read lines until we hit a line that is NOT a number (which implies start of String 2)
        # or until we run out of lines
        while curr_line_idx < len(lines) and lines[curr_line_idx].lstrip('-').isdigit():
            s_indices.append(int(lines[curr_line_idx]))
            curr_line_idx += 1
            
        # --- Parse String 2 ---
        # If there are lines left, the current line must be t0
        if curr_line_idx < len(lines):
            t0 = lines[curr_line_idx]
            curr_line_idx += 1
            t_indices = []
            
            # The remaining lines are indices for t
            while curr_line_idx < len(lines):
                if lines[curr_line_idx].lstrip('-').isdigit():
                    t_indices.append(int(lines[curr_line_idx]))
                curr_line_idx += 1
        else:
            # Handle case where only one string definition exists
            t0 = ""
            t_indices = []

        # Generate the strings
        print(f"Generating String S from base: '{s0}' with {len(s_indices)} steps...")
        final_s = generate_final_string(s0, s_indices)
        
        print(f"Generating String T from base: '{t0}' with {len(t_indices)} steps...")
        final_t = generate_final_string(t0, t_indices)

        return final_s, final_t

    except FileNotFoundError:
        print(f"Error: The file '{file_path}' was not found.")
        return None, None

# --- Main Execution ---
if __name__ == "__main__":
    # You can change this to your input filename
    input_filename = 'input.txt' 
    
    # If running from command line: python script.py input.txt
    if len(sys.argv) > 1:
        input_filename = sys.argv[1]

    result_s, result_t = parse_input_file(input_filename)

    if result_s is not None and result_t is not None:
        print("-" * 30)
        print("FINAL OUTPUT:")
        print(f"String S (Length {len(result_s)}):")
        print(result_s)
        print("\nString T (Length {len(result_t)}):")
        print(result_t)
        print("-" * 30)