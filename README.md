# Earthquake Waveform Analysis System

## Overview

This project was developed during my internship at CSIR-National Geophysical Research Institute (CSIR-NGRI).

The application is developed using Python, ObsPy, and PyQt5 to download, process, analyze, and visualize earthquake waveform data from FDSN web services.

## Features

- Download earthquake waveform data from EarthScope/IRIS
- Load local MiniSEED (.mseed) files
- Waveform visualization
- Recursive STA/LTA trigger detection
- P-wave and S-wave arrival detection (AR Picker)
- Earthquake section plotting
- Earthquake catalog visualization
- Scatter plots and histogram analysis
- Interactive GUI using PyQt5

## Technologies Used

- Python
- ObsPy
- PyQt5
- Matplotlib
- Pandas
- NumPy

## Installation

```bash
pip install -r requirements.txt
```

## Run

```bash
python src/main.py
```

## Project Structure

```
Earthquake-Waveform-Analysis-System/
│── src/
│── datasets/
│── screenshots/
│── docs/
│── README.md
│── requirements.txt
│── .gitignore
```

## Author

Mailaram Sravani
CSIR-NGRI Project Intern