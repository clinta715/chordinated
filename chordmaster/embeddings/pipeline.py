"""
Embedding Processing Pipeline

Preprocessing pipeline for converting MIDI files and chord sequences into
text representations suitable for embedding models like Qwen.
"""

import os
import json
import logging
from typing import List, Dict, Any, Optional, Union, Tuple
from dataclasses import dataclass, field
from pathlib import Path
import numpy as np

# Import music21 for MIDI processing
try:
    from music21 import converter, chord as m21_chord, stream, note, tempo, key
except ImportError:
    print("music21 library is required. Install with: pip install music21")
    exit(1)

# Import existing chord progression system
try:
    from ..vectorizers.midi_vectorizer import MidiChordParser, VectorizationConfig
    from chord_progression_generator import Chord, midi_to_note
except ImportError:
    # Fallback imports for standalone usage
    import sys
    sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    from vectorizers.midi_vectorizer import MidiChordParser, VectorizationConfig
    from chord_progression_generator import Chord, midi_to_note

logger = logging.getLogger(__name__)


@dataclass
class TextPreprocessorConfig:
    """Configuration for text preprocessing."""
    max_sequence_length: int = 512
    include_chord_names: bool = True
    include_chord_qualities: bool = True
    include_key_info: bool = True
    include_tempo_info: bool = True
    include_rhythm_info: bool = True
    include_metadata: bool = True
    separator: str = " | "
    format_template: str = "{chord_sequence}"
    chord_format: str = "{root}{quality}"
    metadata_keys: List[str] = field(default_factory=lambda: ['title', 'composer', 'key', 'tempo'])


@dataclass
class ProcessedText:
    """Container for processed text data."""
    text: str
    metadata: Dict[str, Any] = field(default_factory=dict)
    tokens: List[str] = field(default_factory=list)
    token_count: int = 0


class MidiTextPreprocessor:
    """
    Preprocesses MIDI files into text representations for embedding.

    Extracts chord sequences, metadata, and musical features to create
    comprehensive text descriptions suitable for embedding models.
    """

    def __init__(self, config: Optional[TextPreprocessorConfig] = None):
        self.config = config or TextPreprocessorConfig()
        self.parser = MidiChordParser(VectorizationConfig())

    def preprocess_midi_file(self, midi_file: Union[str, Path]) -> ProcessedText:
        """
        Preprocess a MIDI file into text representation.

        Args:
            midi_file: Path to MIDI file

        Returns:
            ProcessedText object with text and metadata
        """
        try:
            midi_path = Path(midi_file)
            if not midi_path.exists():
                raise FileNotFoundError(f"MIDI file not found: {midi_file}")

            # Parse MIDI file
            score = converter.parse(str(midi_path))

            # Extract metadata
            metadata = self._extract_metadata(score, midi_path)

            # Extract chord sequence
            chords = self.parser.parse_midi_to_chords(str(midi_path))

            # Extract additional musical features
            features = self._extract_musical_features(score, chords)

            # Generate text representation
            text = self._generate_text_representation(chords, features, metadata)

            # Tokenize and count
            tokens = self._tokenize_text(text)
            token_count = len(tokens)

            # Truncate if necessary
            if token_count > self.config.max_sequence_length:
                text = self._truncate_text(text, self.config.max_sequence_length)
                tokens = self._tokenize_text(text)
                token_count = len(tokens)

            return ProcessedText(
                text=text,
                metadata={**metadata, **features},
                tokens=tokens,
                token_count=token_count
            )

        except Exception as e:
            logger.error(f"Error preprocessing MIDI file {midi_file}: {e}")
            return ProcessedText(
                text=f"Error processing MIDI file: {e}",
                metadata={"error": str(e), "file": str(midi_file)}
            )

    def _extract_metadata(self, score: stream.Score, midi_path: Path) -> Dict[str, Any]:
        """Extract metadata from MIDI file."""
        metadata = {}

        if self.config.include_metadata:
            try:
                # File metadata
                metadata['filename'] = midi_path.name
                metadata['file_size'] = midi_path.stat().st_size

                # Score metadata
                if hasattr(score, 'metadata'):
                    md = score.metadata
                    if md.title:
                        metadata['title'] = md.title
                    if md.composer:
                        metadata['composer'] = md.composer

                # Key signature
                key_sigs = score.flatten().getElementsByClass(key.KeySignature)
                if key_sigs:
                    metadata['key'] = str(key_sigs[0])
                    metadata['sharps'] = key_sigs[0].sharps

                # Time signature
                time_sigs = score.flatten().getElementsByClass('TimeSignature')
                if time_sigs:
                    ts = time_sigs[0]
                    metadata['time_signature'] = f"{ts.numerator}/{ts.denominator}"

            except Exception as e:
                logger.warning(f"Error extracting metadata: {e}")

        return metadata

    def _extract_musical_features(self, score: stream.Score, chords: List[Chord]) -> Dict[str, Any]:
        """Extract musical features from score."""
        features = {}

        try:
            # Tempo information
            if self.config.include_tempo_info:
                tempo_marks = score.flatten().getElementsByClass(tempo.MetronomeMark)
                if tempo_marks:
                    features['tempo'] = float(tempo_marks[0].number)
                    features['tempo_name'] = tempo_marks[0].text or 'Unknown'

            # Duration analysis
            total_duration = 0.0
            note_count = 0

            if isinstance(score, stream.Score):
                parts = score.parts
            else:
                parts = [score]

            for part in parts:
                for element in part.flatten():
                    if isinstance(element, (note.Note, m21_chord.Chord)):
                        total_duration += float(element.duration.quarterLength)
                        note_count += 1

            if note_count > 0:
                features['total_duration'] = total_duration
                features['average_note_duration'] = total_duration / note_count
                features['note_count'] = note_count

            # Chord progression analysis
            if chords and self.config.include_chord_names:
                features['chord_count'] = len(chords)
                features['unique_chords'] = len(set(str(c) for c in chords))

                # Chord quality distribution
                qualities = [str(chord.quality) for chord in chords if chord.quality]
                if qualities:
                    quality_counts = {}
                    for quality in qualities:
                        quality_counts[quality] = quality_counts.get(quality, 0) + 1
                    features['chord_qualities'] = quality_counts

                # Root note distribution
                roots = [str(chord.root) for chord in chords if chord.root]
                if roots:
                    root_counts = {}
                    for root in roots:
                        root_counts[root] = root_counts.get(root, 0) + 1
                    features['chord_roots'] = root_counts

        except Exception as e:
            logger.warning(f"Error extracting musical features: {e}")

        return features

    def _generate_text_representation(self, chords: List[Chord],
                                    features: Dict[str, Any],
                                    metadata: Dict[str, Any]) -> str:
        """Generate text representation from chords and features."""
        parts = []

        # Chord sequence
        if chords and self.config.include_chord_names:
            chord_strs = []
            for i, chord in enumerate(chords):
                if self.config.chord_format == "{root}{quality}":
                    chord_str = f"{chord.root}{chord.quality}"
                else:
                    chord_str = str(chord)
                chord_strs.append(chord_str)

            parts.append(f"chord progression: {' -> '.join(chord_strs)}")

        # Musical features
        feature_parts = []
        if self.config.include_tempo_info and 'tempo' in features:
            tempo = features['tempo']
            tempo_name = features.get('tempo_name', 'Unknown')
            feature_parts.append(f"tempo: {tempo} BPM ({tempo_name})")

        if self.config.include_key_info and 'key' in metadata:
            feature_parts.append(f"key: {metadata['key']}")

        if feature_parts:
            parts.append(f"features: {', '.join(feature_parts)}")

        # Metadata
        if self.config.include_metadata:
            meta_parts = []
            for key in self.config.metadata_keys:
                if key in metadata and metadata[key]:
                    meta_parts.append(f"{key}: {metadata[key]}")

            if meta_parts:
                parts.append(f"metadata: {', '.join(meta_parts)}")

        # Combine all parts
        text = self.config.separator.join(parts)

        # Apply template if specified
        if self.config.format_template != "{chord_sequence}":
            text = self.config.format_template.format(
                chord_sequence=text,
                **features,
                **metadata
            )

        return text

    def _tokenize_text(self, text: str) -> List[str]:
        """Simple tokenization by splitting on whitespace and punctuation."""
        import re
        # Split on whitespace and keep punctuation as separate tokens
        tokens = re.findall(r'\w+|[^\w\s]', text)
        return tokens

    def _truncate_text(self, text: str, max_tokens: int) -> str:
        """Truncate text to maximum token count."""
        tokens = self._tokenize_text(text)
        if len(tokens) <= max_tokens:
            return text

        truncated_tokens = tokens[:max_tokens]
        return ' '.join(truncated_tokens)


class ChordSequencePreprocessor:
    """
    Preprocesses chord sequences into text representations for embedding.

    Converts lists of Chord objects into descriptive text suitable for
    embedding models, with optional context and formatting.
    """

    def __init__(self, config: Optional[TextPreprocessorConfig] = None):
        self.config = config or TextPreprocessorConfig()

    def preprocess_chord_sequence(self, chords: List[Chord],
                                context: Optional[Dict[str, Any]] = None) -> ProcessedText:
        """
        Preprocess a chord sequence into text representation.

        Args:
            chords: List of Chord objects
            context: Additional context information

        Returns:
            ProcessedText object with text and metadata
        """
        if not chords:
            return ProcessedText(
                text="Empty chord sequence",
                metadata={"error": "No chords provided"}
            )

        context = context or {}

        # Generate chord sequence text
        chord_texts = []
        for i, chord in enumerate(chords):
            chord_text = self._format_chord(chord, i, len(chords))
            chord_texts.append(chord_text)

        # Create main text
        sequence_text = " -> ".join(chord_texts)

        # Add context if available
        context_parts = []
        if self.config.include_key_info and 'key' in context:
            context_parts.append(f"key: {context['key']}")
        if self.config.include_tempo_info and 'tempo' in context:
            context_parts.append(f"tempo: {context['tempo']} BPM")

        if context_parts:
            main_text = f"{sequence_text} | {', '.join(context_parts)}"
        else:
            main_text = sequence_text

        # Generate metadata
        metadata = {
            'chord_count': len(chords),
            'unique_chords': len(set(str(c) for c in chords)),
            'sequence_length': len(chords),
            **context
        }

        # Add chord analysis
        qualities = [str(chord.quality) for chord in chords if chord.quality]
        if qualities:
            quality_counts = {}
            for quality in qualities:
                quality_counts[quality] = quality_counts.get(quality, 0) + 1
            metadata['chord_qualities'] = quality_counts

        roots = [str(chord.root) for chord in chords if chord.root]
        if roots:
            root_counts = {}
            for root in roots:
                root_counts[root] = root_counts.get(root, 0) + 1
            metadata['chord_roots'] = root_counts

        # Tokenize and count
        tokens = self._tokenize_text(main_text)
        token_count = len(tokens)

        # Truncate if necessary
        if token_count > self.config.max_sequence_length:
            main_text = self._truncate_text(main_text, self.config.max_sequence_length)
            tokens = self._tokenize_text(main_text)
            token_count = len(tokens)

        return ProcessedText(
            text=main_text,
            metadata=metadata,
            tokens=tokens,
            token_count=token_count
        )

    def _format_chord(self, chord: Chord, index: int, total: int) -> str:
        """Format a single chord for text representation."""
        if self.config.chord_format == "{root}{quality}":
            return f"{chord.root}{chord.quality}"
        elif self.config.chord_format == "{root} {quality}":
            return f"{chord.root} {chord.quality}"
        else:
            return str(chord)

    def _tokenize_text(self, text: str) -> List[str]:
        """Simple tokenization by splitting on whitespace and punctuation."""
        import re
        tokens = re.findall(r'\w+|[^\w\s]', text)
        return tokens

    def _truncate_text(self, text: str, max_tokens: int) -> str:
        """Truncate text to maximum token count."""
        tokens = self._tokenize_text(text)
        if len(tokens) <= max_tokens:
            return text

        truncated_tokens = tokens[:max_tokens]
        return ' '.join(truncated_tokens)


class BatchTextProcessor:
    """
    Batch processor for multiple texts or files.

    Handles batching of preprocessing operations for efficiency.
    """

    def __init__(self, config: Optional[TextPreprocessorConfig] = None,
                 batch_size: int = 10):
        self.config = config or TextPreprocessorConfig()
        self.batch_size = batch_size
        self.midi_processor = MidiTextPreprocessor(self.config)
        self.chord_processor = ChordSequencePreprocessor(self.config)

    def preprocess_midi_batch(self, midi_files: List[Union[str, Path]]) -> List[ProcessedText]:
        """
        Preprocess a batch of MIDI files.

        Args:
            midi_files: List of MIDI file paths

        Returns:
            List of ProcessedText objects
        """
        results = []

        for i in range(0, len(midi_files), self.batch_size):
            batch = midi_files[i:i + self.batch_size]
            logger.info(f"Processing MIDI batch {i//self.batch_size + 1}: {len(batch)} files")

            for midi_file in batch:
                try:
                    result = self.midi_processor.preprocess_midi_file(midi_file)
                    results.append(result)
                except Exception as e:
                    logger.error(f"Failed to process {midi_file}: {e}")
                    results.append(ProcessedText(
                        text=f"Error processing {midi_file}",
                        metadata={"error": str(e), "file": str(midi_file)}
                    ))

        return results

    def preprocess_chord_batch(self, chord_sequences: List[List[Chord]],
                             contexts: Optional[List[Dict[str, Any]]] = None) -> List[ProcessedText]:
        """
        Preprocess a batch of chord sequences.

        Args:
            chord_sequences: List of chord sequence lists
            contexts: Optional context information for each sequence

        Returns:
            List of ProcessedText objects
        """
        if contexts is None:
            contexts = [{}] * len(chord_sequences)

        results = []

        for i in range(0, len(chord_sequences), self.batch_size):
            batch_chords = chord_sequences[i:i + self.batch_size]
            batch_contexts = contexts[i:i + self.batch_size]

            logger.info(f"Processing chord batch {i//self.batch_size + 1}: {len(batch_chords)} sequences")

            for chords, context in zip(batch_chords, batch_contexts):
                try:
                    result = self.chord_processor.preprocess_chord_sequence(chords, context)
                    results.append(result)
                except Exception as e:
                    logger.error(f"Failed to process chord sequence: {e}")
                    results.append(ProcessedText(
                        text="Error processing chord sequence",
                        metadata={"error": str(e)}
                    ))

        return results


def create_default_preprocessor() -> BatchTextProcessor:
    """Create a default text preprocessor with standard configuration."""
    config = TextPreprocessorConfig(
        max_sequence_length=512,
        include_chord_names=True,
        include_chord_qualities=True,
        include_key_info=True,
        include_tempo_info=True,
        include_rhythm_info=True,
        include_metadata=True,
        separator=" | ",
        format_template="{chord_sequence}",
        chord_format="{root}{quality}",
        metadata_keys=['title', 'composer', 'key', 'tempo', 'time_signature']
    )

    return BatchTextProcessor(config=config, batch_size=10)