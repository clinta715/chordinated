# Read the file
with open('chordmaster/vector_stores/test_qdrant.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find and fix the malformed string literal around line 242
for i, line in enumerate(lines):
    if i >= 240 and i <= 245:
        print(f'Line {i+1}: {repr(line)}')

# Fix the specific malformed line
lines[241] = '    logger.info(f"=== Test Results ====")\n'
lines[242] = '    logger.info(f"Passed: {passed}/{total}")\n'

# Write the file back
with open('chordmaster/vector_stores/test_qdrant.py', 'w', encoding='utf-8') as f:
    f.writelines(lines)

print('Fixed syntax error in test_qdrant.py')