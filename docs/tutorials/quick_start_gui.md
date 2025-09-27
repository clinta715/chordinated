# 5-Minute GUI Quick Start

Get started with ChordMaster's graphical user interface in just 5 minutes!

## What You'll Learn

In this tutorial, you'll learn how to:
- Install and launch the ChordMaster GUI
- Upload and analyze MIDI files
- Generate chord progressions with the visual interface
- Search for similar progressions
- Export and share your results

## Prerequisites

- Modern web browser (Chrome, Firefox, Safari, Edge)
- ChordMaster backend running (see [Setup Guide](../setup_guide.md))
- 5 minutes of time

## Step 1: Launch the GUI (1 minute)

### Option 1: Development Server
```bash
# Navigate to GUI directory
cd chordmaster/gui/web

# Install dependencies (first time only)
npm install

# Start development server
npm run dev
```

### Option 2: Production Build
```bash
# Build for production
npm run build

# Serve static files
npx serve dist
```

### Open in Browser
Navigate to `http://localhost:3000` in your web browser.

You should see the ChordMaster logo and a clean, modern interface with navigation tabs.

## Step 2: Upload Your First MIDI File (1 minute)

### Drag and Drop
1. Click on the **"Analyze"** tab in the navigation bar
2. Look for the upload area with the dashed border
3. Drag a MIDI file from your computer into the upload zone
   - Or click the upload area to browse and select a file

### Upload Progress
- Watch the progress indicator as your file is processed
- The system will automatically analyze the file and extract features
- Results will appear in the analysis panel below

### Try with Sample Files
If you don't have MIDI files, you can:
1. Generate one using the CLI: `chordmaster generate --key C --mode major --length 8 --output-format midi --output-file sample.mid`
2. Then upload `sample.mid` to the GUI

## Step 3: Generate Chord Progressions (1 minute)

### Switch to Generate Tab
Click on the **"Generate"** tab in the navigation bar.

### Set Basic Parameters
1. **Key**: Select "C" from the dropdown (or try A, G, etc.)
2. **Mode**: Choose "Major" (or experiment with Minor, Dorian, etc.)
3. **Length**: Set to "8" chords
4. **Complexity**: Try "3" (intermediate level)

### Generate and Preview
1. Click the **"Generate"** button
2. Watch the chord progression appear in the preview area
3. Click on individual chords to hear them play
4. Use the playback controls to hear the full progression

### Experiment with Settings
Try different combinations:
- **Key + Mode**: A Minor, D Dorian, G Mixolydian
- **Complexity**: 1 (simple), 5 (complex)
- **Length**: 4 (short), 16 (long)
- **Extensions**: Toggle "Use Extensions" for richer chords

## Step 4: Search for Similar Progressions (1 minute)

### Switch to Search Tab
Click on the **"Search"** tab in the navigation bar.

### Perform Similarity Search
1. **Upload Query**: Drag a MIDI file into the search upload area
2. **Set Filters**: Choose key, mode, or complexity filters if desired
3. **Search**: Click the search button
4. **View Results**: See similar progressions ranked by similarity score

### Explore Results
- **Similarity Scores**: Higher scores = more similar
- **Metadata**: View generation parameters and details
- **Preview**: Click on results to preview similar progressions
- **Compare**: Compare multiple progressions side-by-side

### Visualization Modes
Try different visualization options:
- **Network Graph**: See relationships between progressions
- **Matrix View**: Heatmap of similarity scores
- **Timeline**: Temporal progression analysis

## Step 5: Export Your Results (1 minute)

### Export Generated Progressions
1. Go to the **"Generate"** tab
2. Generate a progression you like
3. Click **"Export"** button
4. Choose format: MIDI, JSON, or CSV
5. Select destination and save

### Export Analysis Results
1. Go to the **"Analyze"** tab
2. Upload and analyze a MIDI file
3. Click **"Export Results"**
4. Choose format and save analysis data

### Export Search Results
1. Go to the **"Search"** tab
2. Perform a search
3. Select interesting results
4. Click **"Export Selected"** to save multiple progressions

## Bonus: Advanced GUI Features (2 minutes)

### Real-Time Parameter Control
1. In the Generate tab, adjust parameters while viewing preview
2. Notice how chord suggestions change in real-time
3. Use the "Randomness" slider to control creativity vs. structure

### Batch Operations
1. **Batch Upload**: Drag multiple MIDI files at once
2. **Batch Analysis**: Analyze entire folders of files
3. **Batch Export**: Export multiple progressions simultaneously

### Customization Options
1. **Theme**: Try light/dark themes in Settings
2. **Audio Settings**: Adjust playback instruments and effects
3. **Export Preferences**: Set default formats and destinations

### Keyboard Shortcuts
- **Ctrl+S**: Save/export current progression
- **Ctrl+O**: Open file dialog
- **Space**: Play/pause audio preview
- **Tab**: Navigate between interface sections

## Troubleshooting

### GUI Won't Load
- Check browser console (F12) for JavaScript errors
- Ensure backend API is running on port 8000
- Try clearing browser cache and reloading
- Check firewall settings if using remote backend

### Upload Issues
- Verify file is a valid MIDI format (.mid, .midi)
- Check file size (limit is usually 50MB)
- Try a different browser if issues persist
- Check network connectivity

### Audio Problems
- Ensure browser allows audio playback
- Check system audio settings
- Try different audio output devices
- Verify MIDI soundfont is loaded

### Search Not Working
- Ensure vector database is initialized
- Check that files have been added to database
- Verify search parameters are valid
- Check browser network tab for API errors

## What You've Accomplished

In just 5 minutes, you've learned how to:

✅ Launch the ChordMaster GUI
✅ Upload and analyze MIDI files
✅ Generate chord progressions with visual controls
✅ Search for similar progressions with interactive results
✅ Export progressions and analysis data

## Next Steps

Now that you're comfortable with the GUI basics, try:

- **[CLI Quick Start](quick_start_cli.md)**: Learn the command-line interface
- **[Advanced Features](advanced_features.md)**: Explore advanced GUI capabilities
- **[Integration Examples](integration_examples.md)**: See how to integrate with DAWs
- **[GUI Guide](../gui_guide.md)**: Master all GUI features and options
- **[Implementation Guide](../implementation_guide.md)**: Understand the system architecture

## Getting Help

- **Main Documentation**: See the [README](../../README.md) for comprehensive information
- **Full GUI Guide**: Check [GUI Guide](../gui_guide.md) for detailed interface reference
- **Support**: Visit [Support Documentation](../support/) for troubleshooting and FAQs
- **Browser Help**: Use F12 developer tools to debug any issues

Congratulations! You're now ready to use ChordMaster's intuitive graphical interface for music creation and analysis. 🎵✨