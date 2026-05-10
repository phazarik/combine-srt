import sys
import glob
import argparse
from datetime import datetime, timedelta
from collections import defaultdict

def main():
    parser = argparse.ArgumentParser(description="Combine and sync multiple SRT subtitle files.")
    parser.add_argument('--subs', nargs='+', required=True, help='List of subtitle files. Supports wildcards.')
    parser.add_argument('--ref', type=int, default=1, help='Specify the file for timing reference.')
    parser.add_argument('--order', nargs='+', type=int, help='Specify the top-to-bottom order')
    parser.add_argument('--output', default='combined.srt', help='Output file name.')
    parser.add_argument('--tolerance', type=float, default=5.0, help='Maximum time difference for overlapping')
    
    args = parser.parse_args()

    ## Safely handle wildcard expansion (cross-platform)
    sub_files = []
    for pattern in args.subs:
        matched = glob.glob(pattern)
        if matched: sub_files.extend(matched)
        else: sub_files.append(pattern)

    ## Filter and keep SRT files only
    sub_files = [f for f in sub_files if f.lower().endswith('.srt')]
            
    if len(sub_files) < 1:
        print("Error: Please provide at least one subtitle file.")
        sys.exit(1)

    ## Validate reference index
    ref_idx = args.ref
    if ref_idx < 0 or ref_idx >= len(sub_files):
        print(f"Error: --ref index must be between 0 and {len(sub_files)-1}.")
        sys.exit(1)

    ## Validate or initialize order
    order = args.order
    if order is None: order = list(range(len(sub_files)))
    else:
        if any(idx < 0 or idx >= len(sub_files) for idx in order):
            print(f"Error: --order indices must be between 0 and {len(sub_files)-1}.")
            sys.exit(1)

    print(f"Using '{sub_files[ref_idx]}' (Index {ref_idx}) as the base timing reference...")
    
    ## Parse all files
    parsed_subs = [parse_srt(f) for f in sub_files]
    base_subs = parsed_subs[ref_idx]
    
    ## Structure: mapped_texts[base_idx][file_index] = list of texts
    combined_data = defaultdict(lambda: defaultdict(list))
    
    ## Populate the map with the base file's text using its actual file index
    for sub in base_subs: combined_data[sub['idx']][ref_idx].append(sub['text'])

    ## Map all OTHER files to the base file's timings
    for file_idx in range(len(parsed_subs)):
        if file_idx == ref_idx: continue
            
        other_subs = parsed_subs[file_idx]
        for other_sub in other_subs:
            other_mid = (other_sub['start'] + other_sub['end']) / 2
            
            closest_base = None
            min_diff = float('inf')
            
            for base_sub in base_subs:
                base_mid = (base_sub['start'] + base_sub['end']) / 2
                diff = abs(other_mid - base_mid)
                if diff < min_diff:
                    min_diff = diff
                    closest_base = base_sub
                    
            if min_diff < args.tolerance and closest_base:
                combined_data[closest_base['idx']][file_idx].append(other_sub['text'])

    ## Assemble the final combined SRT
    output_lines = []
    for base_sub in base_subs:
        b_idx = base_sub['idx']
        output_lines.append(b_idx)
        output_lines.append(base_sub['time_str'])
        
        ## Append texts according to the user-defined order
        for file_idx in order:
            if file_idx in combined_data[b_idx]:
                text = '\n'.join(combined_data[b_idx][file_idx])
                if text.strip():  ## Avoid adding completely empty lines if missing
                    output_lines.append(text)
                
        output_lines.append("") ## Empty line to separate SRT blocks

    with open(args.output, 'w', encoding='utf-8') as f:
        f.write('\n'.join(output_lines))
        
    print(f"Successfully combined {len(sub_files)} files!")
    print(f"Order of text from top to bottom: {[sub_files[i] for i in order]}")
    print(f"Saved to: {args.output}")

##------------------------------------------------------
def parse_srt(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        content = f.read()
        
    blocks = content.strip().split('\n\n')
    subs = []
    
    for block in blocks:
        lines = block.split('\n')
        if len(lines) >= 3:
            idx = lines[0].strip()
            times = lines[1].strip()
            text = '\n'.join(lines[2:])
            
            try:
                start_str, end_str = times.split(' --> ')
                start = datetime.strptime(start_str.strip(), '%H:%M:%S,%f')
                end = datetime.strptime(end_str.strip(), '%H:%M:%S,%f')
                
                start_sec = timedelta(hours=start.hour, minutes=start.minute, seconds=start.second, microseconds=start.microsecond).total_seconds()
                end_sec = timedelta(hours=end.hour, minutes=end.minute, seconds=end.second, microseconds=end.microsecond).total_seconds()
                
                subs.append({
                    'idx': idx, 
                    'start': start_sec, 
                    'end': end_sec, 
                    'text': text, 
                    'time_str': times
                })
            except Exception:
                continue
    return subs

if __name__ == "__main__":  main()
