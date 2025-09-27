#!/usr/bin/env python3
"""
Demonstration script for MIDI variation generation capabilities of ChordMaster.

This script showcases different chord progression generation parameters:
- Basic major/minor progressions
- Complex jazz progressions
- Different musical modes (dorian, mixolydian, etc.)
- Various lengths and complexity levels
- The effect of randomness factor on output
"""

import subprocess
import os
import sys
from pathlib import Path

def run_command(description, cmd_args):
    """Run a chord progression generation command and return the result."""
    print(f"\n--- {description} ---")
    cmd = [sys.executable, 'chord_progression_generator_fixed.py'] + cmd_args
    print(f"Command: {' '.join(cmd)}")
    
    result = subprocess.run(cmd, capture_output=True, text=True)
    
    if result.returncode == 0:
        # Extract the filename from the output
        lines = result.stdout.split('\n')
        filename = None
        for line in lines:
            if line.startswith('MIDI file created:'):
                filename = line.replace('MIDI file created: ', '').strip()
                break
        
        print(f"✓ Success: {filename or 'Generated successfully'}")
        if filename:
            print(f"  File: {filename}")
        return filename
    else:
        print(f"✗ Error: {result.stderr}")
        return None

def demonstrate_basic_progressions():
    """Demonstrate basic major/minor progressions."""
    print("\n" + "="*60)
    print("DEMONSTRATING BASIC MAJOR/MINOR PROGRESSIONS")
    print("="*60)
    
    examples = [
        {
            'description': 'Basic C Major progression (simple)',
            'args': ['--key', 'C', '--mode', 'major', '--length', '4', '--complexity', '1', '--randomness', '0.0']
        },
        {
            'description': 'Basic A Minor progression (simple)',
            'args': ['--key', 'A', '--mode', 'minor', '--length', '4', '--complexity', '1', '--randomness', '0.0']
        },
        {
            'description': 'C Major with more complexity',
            'args': ['--key', 'C', '--mode', 'major', '--length', '8', '--complexity', '3', '--randomness', '0.2']
        },
        {
            'description': 'A Minor with extensions',
            'args': ['--key', 'A', '--mode', 'minor', '--length', '8', '--complexity', '3', '--randomness', '0.3', '--use-extensions']
        }
    ]
    
    files = []
    for example in examples:
        filename = run_command(example['description'], example['args'])
        if filename:
            files.append(filename)
    
    return files

def demonstrate_complex_jazz():
    """Demonstrate complex jazz progressions."""
    print("\n" + "="*60)
    print("DEMONSTRATING COMPLEX JAZZ PROGRESSIONS")
    print("="*60)
    
    examples = [
        {
            'description': 'Jazz progression in C Major with extensions',
            'args': ['--key', 'C', '--mode', 'major', '--length', '8', '--complexity', '4', '--randomness', '0.1', '--use-extensions']
        },
        {
            'description': 'Jazz progression in Bb Major with high complexity',
            'args': ['--key', 'Bb', '--mode', 'major', '--length', '12', '--complexity', '5', '--randomness', '0.2', '--use-extensions']
        },
        {
            'description': 'Complex jazz in D Minor with extensions',
            'args': ['--key', 'D', '--mode', 'minor', '--length', '16', '--complexity', '5', '--randomness', '0.3', '--use-extensions']
        }
    ]
    
    files = []
    for example in examples:
        filename = run_command(example['description'], example['args'])
        if filename:
            files.append(filename)
    
    return files

def demonstrate_different_modes():
    """Demonstrate different musical modes."""
    print("\n" + "="*60)
    print("DEMONSTRATING DIFFERENT MUSICAL MODES")
    print("="*60)
    
    modes = ['dorian', 'phrygian', 'lydian', 'mixolydian', 'locrian', 'harmonic_minor']
    files = []
    
    for i, mode in enumerate(modes):
        key = ['D', 'E', 'F', 'G', 'A', 'B'][i]
        description = f'{mode.capitalize()} mode in {key}'
        args = ['--key', key, '--mode', mode, '--length', '8', '--complexity', '3', '--randomness', '0.2']
        
        filename = run_command(description, args)
        if filename:
            files.append(filename)
    
    # Also add major and minor for comparison
    for mode in ['major', 'minor']:
        description = f'{mode.capitalize()} mode in C'
        args = ['--key', 'C', '--mode', mode, '--length', '8', '--complexity', '3', '--randomness', '0.2']
        
        filename = run_command(description, args)
        if filename:
            files.append(filename)
    
    return files

def demonstrate_various_lengths():
    """Demonstrate various lengths and complexity levels."""
    print("\n" + "="*60)
    print("DEMONSTRATING VARIOUS LENGTHS AND COMPLEXITY LEVELS")
    print("="*60)
    
    examples = [
        {
            'description': 'Short 4-chord progression (simple)',
            'args': ['--key', 'G', '--mode', 'major', '--length', '4', '--complexity', '1', '--randomness', '0.1']
        },
        {
            'description': 'Medium 8-chord progression (medium complexity)',
            'args': ['--key', 'G', '--mode', 'major', '--length', '8', '--complexity', '3', '--randomness', '0.2']
        },
        {
            'description': 'Long 16-chord progression (high complexity)',
            'args': ['--key', 'G', '--mode', 'major', '--length', '16', '--complexity', '4', '--randomness', '0.3']
        },
        {
            'description': 'Very long 32-chord progression (maximum complexity)',
            'args': ['--key', 'G', '--mode', 'major', '--length', '32', '--complexity', '5', '--randomness', '0.4']
        }
    ]
    
    files = []
    for example in examples:
        filename = run_command(example['description'], example['args'])
        if filename:
            files.append(filename)
    
    return files

def demonstrate_randomness_effect():
    """Demonstrate the effect of randomness factor on output."""
    print("\n" + "="*60)
    print("DEMONSTRATING EFFECT OF RANDOMNESS FACTOR")
    print("="*60)
    
    examples = [
        {
            'description': 'Low randomness (0.0) - very predictable',
            'args': ['--key', 'F', '--mode', 'major', '--length', '8', '--complexity', '3', '--randomness', '0.0']
        },
        {
            'description': 'Medium randomness (0.3) - balanced',
            'args': ['--key', 'F', '--mode', 'major', '--length', '8', '--complexity', '3', '--randomness', '0.3']
        },
        {
            'description': 'High randomness (0.7) - creative variations',
            'args': ['--key', 'F', '--mode', 'major', '--length', '8', '--complexity', '3', '--randomness', '0.7']
        },
        {
            'description': 'Maximum randomness (1.0) - most creative',
            'args': ['--key', 'F', '--mode', 'major', '--length', '8', '--complexity', '3', '--randomness', '1.0']
        }
    ]
    
    files = []
    for example in examples:
        filename = run_command(example['description'], example['args'])
        if filename:
            files.append(filename)
    
    return files

def demonstrate_existing_progression_variations():
    """Demonstrate creating variations of existing chord progressions."""
    print("\n" + "="*60)
    print("DEMONSTRATING VARIATIONS OF EXISTING PROGRESSIONS")
    print("="*60)
    
    # This section demonstrates the concept by using different parameters
    # to create variations of a basic progression theme
    base_key = 'C'
    variations = [
        {
            'description': 'C Major - Original progression',
            'args': ['--key', base_key, '--mode', 'major', '--length', '8', '--complexity', '2', '--randomness', '0.1']
        },
        {
            'description': 'C Minor - Mode variation',
            'args': ['--key', base_key, '--mode', 'minor', '--length', '8', '--complexity', '2', '--randomness', '0.1']
        },
        {
            'description': 'C Dorian - Mode variation',
            'args': ['--key', base_key, '--mode', 'dorian', '--length', '8', '--complexity', '2', '--randomness', '0.1']
        },
        {
            'description': 'C Major with extensions - Harmony variation',
            'args': ['--key', base_key, '--mode', 'major', '--length', '8', '--complexity', '4', '--randomness', '0.2', '--use-extensions']
        },
        {
            'description': 'C Major with high randomness - Creative variation',
            'args': ['--key', base_key, '--mode', 'major', '--length', '8', '--complexity', '3', '--randomness', '0.8']
        },
        {
            'description': 'C# Major - Key variation',
            'args': ['--key', 'C#', '--mode', 'major', '--length', '8', '--complexity', '3', '--randomness', '0.3']
        }
    ]
    
    files = []
    for variation in variations:
        filename = run_command(variation['description'], variation['args'])
        if filename:
            files.append(filename)
    
    return files

def main():
    """Main function to run all demonstrations."""
    print("ChordMaster MIDI Variation Generation Demonstration")
    print("="*60)
    
    all_files = []
    
    # Run all demonstrations
    all_files.extend(demonstrate_basic_progressions())
    all_files.extend(demonstrate_complex_jazz())
    all_files.extend(demonstrate_different_modes())
    all_files.extend(demonstrate_various_lengths())
    all_files.extend(demonstrate_randomness_effect())
    all_files.extend(demonstrate_existing_progression_variations())
    
    print("\n" + "="*60)
    print("DEMONSTRATION COMPLETE")
    print("="*60)
    print(f"Total MIDI files generated: {len(all_files)}")
    
    if all_files:
        print("\nGenerated files:")
        for i, filename in enumerate(all_files, 1):
            print(f"  {i:2d}. {filename}")
    
    print("\nDemonstration parameters explored:")
    print("  - Keys: C, D, E, F, G, A, B, C#, Bb")
    print("  - Modes: major, minor, dorian, phrygian, lydian, mixolydian, locrian, harmonic_minor")
    print(" - Lengths: 4, 8, 16, 32 chords")
    print("  - Complexities: 1-5 (simple to complex)")
    print("  - Randomness: 0.0-1.0 (predictable to creative)")
    print("  - Extensions: 7th, 9th, 11th, 13th chords (when enabled)")

if __name__ == "__main__":
    main()