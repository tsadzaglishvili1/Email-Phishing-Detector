# Email Phishing Detector

A Python-based desktop application that identifies potentially suspicious phishing emails using predefined keywords, text patterns and URL detection.

## Project Overview

This project was developed to explore basic cybersecurity concepts and demonstrate how simple rule-based techniques can help identify potentially malicious emails.

Users can paste email content into the application and scan it to receive a risk score and threat classification.

## Features

- **Weighted Keyword Detection:** Identifies predefined suspicious keywords and assigns different risk weights.
- **Risk Scoring:** Calculates a score from 0 to 100 based on detected patterns.
- **URL Detection:** Identifies URLs within email content.
- **Text Pattern Analysis:** Checks for excessive capital letters and repeated exclamation marks.
- **Threat Classification:** Categorizes results as LOW, MEDIUM, HIGH or CRITICAL.
- **Graphical Interface:** Provides an interactive desktop interface built with Tkinter.
- **Alerts:** Provides sound or voice warnings for higher-risk results.

## Technologies Used

- Python 3
- Tkinter
- Regular Expressions (re)
- Threading
- OS and Time modules

## How It Works

The application analyzes the provided email text using a predefined dictionary of suspicious keywords, each assigned a specific weight.

It also checks for suspicious URLs, excessive capitalization and repeated exclamation marks.

These indicators contribute to an overall risk score, which determines the final threat classification.

## How to Run

1. Make sure Python 3 is installed.
2. Clone this repository:

   `git clone https://github.com/tsadzaglishvili1/Email-Phishing-Detector.git`

3. Open the project directory.
4. Run the application:

   `python3 main.py`

## Limitations

This is a basic rule-based detection project. It does not use machine learning or advanced threat intelligence. Its results depend on predefined keywords and text-based indicators, so it may produce false positives or fail to identify sophisticated phishing attempts.

## Purpose

This project was created as a practical Python and cybersecurity learning project to explore basic phishing detection techniques and risk-based text analysis.
