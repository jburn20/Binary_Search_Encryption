import time
import sys
# plagiarize myself
from utils import FAST_CLEAR, center_text, GREEN, RESET, get_terminal_width

class Node:
    def __init__(self, val):
        self.val = val
        self.left = None
        self.right = None

def build_level_order_tree(text):
    if not text: return None
    root = Node(text[0])
    queue = [root]
    i = 1
    while i < len(text):
        current = queue.pop(0)
        if i < len(text):
            current.left = Node(text[i])
            queue.append(current.left)
            i += 1
        if i < len(text):
            current.right = Node(text[i])
            queue.append(current.right)
            i += 1
    return root


def get_in_order_sequence(node):
    """Left -> Root -> Right (Yields DBEAFCG)"""
    if not node: return []
    return get_in_order_sequence(node.left) + [node.val] + get_in_order_sequence(node.right)

def get_pre_order_sequence(node):
    """Root -> Left -> Right"""
    if not node: return []
    return [node.val] + get_pre_order_sequence(node.left) + get_pre_order_sequence(node.right)

def get_post_order_sequence(node):
    """Left -> Right -> Root"""
    if not node: return []
    return get_post_order_sequence(node.left) + get_post_order_sequence(node.right) + [node.val]


def get_tree_ascii_lines(node, highlight_val=None):
    """Builds the tree lines. Injects ANSI colors if a highlight_val is active."""
    if node is None:
        return [], 0, 0, 0

    s = str(node.val)
    s_display = f"{GREEN}{s}{RESET}" if s == highlight_val else s
    u = len(s) 

    if node.left is None and node.right is None:
        return [s_display], u, 1, u // 2

    if node.left is None:
        lines, n, p, x = get_tree_ascii_lines(node.right, highlight_val)
        first_line = s_display + x * '_' + (n - x) * ' '
        second_line = (u + x) * ' ' + '\\' + (n - x - 1) * ' '
        shifted_lines = [u * ' ' + line for line in lines]
        return [first_line, second_line] + shifted_lines, n + u, p + 2, u // 2

    if node.right is None:
        lines, n, p, x = get_tree_ascii_lines(node.left, highlight_val)
        first_line = (x + 1) * ' ' + (n - x - 1) * '_' + s_display
        second_line = x * ' ' + '/' + (n - x - 1 + u) * ' '
        shifted_lines = [line + u * ' ' for line in lines]
        return [first_line, second_line] + shifted_lines, n + u, p + 2, n + u // 2

    left_lines, left_n, left_p, left_x = get_tree_ascii_lines(node.left, highlight_val)
    right_lines, right_n, right_p, right_x = get_tree_ascii_lines(node.right, highlight_val)
    
    first_line = (left_x + 1) * ' ' + (left_n - left_x - 1) * '_' + s_display + right_x * '_' + (right_n - right_x) * ' '
    second_line = left_x * ' ' + '/' + (left_n - left_x - 1 + u + right_x) * ' ' + '\\' + (right_n - right_x - 1) * ' '
    
    if left_p < right_p:
        left_lines += [' ' * left_n] * (right_p - left_p)
    elif right_p < left_p:
        right_lines += [' ' * right_n] * (left_p - right_p)
        
    zipped_lines = [a + u * ' ' + b for a, b in zip(left_lines, right_lines)]
    return [first_line, second_line] + zipped_lines, left_n + right_n + u, max(left_p, right_p) + 2, left_n + u // 2


def animate_tree_reveal(root, delay=0.3):
    """Animates the initial building of the tree from top to bottom."""
    lines, _, _, _ = get_tree_ascii_lines(root) # No highlight during build
    terminal_width = get_terminal_width()
    frame_buffer = [FAST_CLEAR, center_text("--- Building Binary Tree ---", terminal_width), ""]
    
    sys.stdout.write("\033[?25l") # Hide cursor
    try:
        for line in lines:
            frame_buffer.append(center_text(line, terminal_width))
            sys.stdout.write("\n".join(frame_buffer) + "\n")
            sys.stdout.flush()
            time.sleep(delay)
            
        print("\n" + center_text(f"{GREEN}Tree built and ready!{RESET}", terminal_width))
        time.sleep(1.5)
    finally:
        sys.stdout.write(RESET + "\033[?25h" + "\n")

def animate_traversal(root, sequence, traversal_name="In-Order", delay=0.6):
    """Highlights nodes and builds the ciphertext string."""
    terminal_width = get_terminal_width()
    encrypted_string = ""

    sys.stdout.write("\033[?25l") 
    try:
        for current_val in sequence:
            frame_buffer = [FAST_CLEAR]
            frame_buffer.append(center_text(f"--- Encrypting via {traversal_name} Traversal ---", terminal_width))
            frame_buffer.append("")

            lines, _, _, _ = get_tree_ascii_lines(root, highlight_val=current_val)
            for line in lines:
                frame_buffer.append(center_text(line, terminal_width))
            
            frame_buffer.append("")
            frame_buffer.append(center_text("-" * 30, terminal_width))
            
            encrypted_string += current_val
            frame_buffer.append(center_text(f"Encrypted String: {GREEN}{encrypted_string}{RESET}", terminal_width))
            
            sys.stdout.write("\n".join(frame_buffer) + "\n")
            sys.stdout.flush()
            time.sleep(delay)
            
        time.sleep(1)
        print("\n" + center_text(f"Final Ciphertext: {encrypted_string}", terminal_width))
    finally:
        sys.stdout.write(RESET + "\033[?25h" + "\n")


if __name__ == "__main__":
    plaintext = "ABCDEFG"
    
    # 1. Build the Data Structure
    tree_root = build_level_order_tree(plaintext)
    
    # 2. Animate the Construction
    animate_tree_reveal(tree_root, delay=0.4)
    
    # 3. Present the interactive menu
    terminal_width = get_terminal_width()
    print("\n" + center_text("Select an Encryption Key (Traversal Method):", terminal_width))
    print(center_text("[1] In-Order   (Left, Root, Right)", terminal_width))
    print(center_text("[2] Pre-Order  (Root, Left, Right)", terminal_width))
    print(center_text("[3] Post-Order (Left, Right, Root)", terminal_width))
    
    choice = input("\nChoose 1, 2, or 3: ").strip()
    
    # 4. Route the choice to the correct sequence
    if choice == "1":
        seq = get_in_order_sequence(tree_root)
        animate_traversal(tree_root, seq, "In-Order", delay=0.8)
    elif choice == "2":
        seq = get_pre_order_sequence(tree_root)
        animate_traversal(tree_root, seq, "Pre-Order", delay=0.8)
    elif choice == "3":
        seq = get_post_order_sequence(tree_root)
        animate_traversal(tree_root, seq, "Post-Order", delay=0.8)
    else:
        print(center_text("Invalid choice, defaulting to In-Order...", terminal_width))
        time.sleep(1)
        seq = get_in_order_sequence(tree_root)
        animate_traversal(tree_root, seq, "In-Order", delay=0.8)