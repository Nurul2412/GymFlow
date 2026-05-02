# GymFlow

GymFlow is a web-based workout recommendation application 
designed to help users identify alternative exercises when gym 
equipment or workout is unavailable. 
The application provides a structured and 
interactive way to navigate workout routines by organizing 
exercises based on workout days and muscle groups.

## Overview
GymFlow enables users to select a workout category (e.g., push, pull, legs) and 
corresponding muscle groups, then dynamically suggests 
alternative exercises. The system leverages a 
structured JSON dataset to deliver relevant recommendations, 
simulating real-world decision-making in a gym environment.

## Features
- Selection of workout categories and muscle groups  
- Alternative exercise recommendations based on unavailable equipment  
- Structured data handling using JSON  
- Simple and intuitive user interface  

## Tech Stack:
- Python (Flask)  
- HTML/CSS  
- JSON for data storage

## Project Structure
gymflow/
├── app.py
├── workouts.json
├── templates/
├── static/
└── README.md

## Installation and Usage

1. Clone the repository:
https://github.com/Nurul2412/GymFlow


2. Navigate to the project directory:
cd gymflow


3. Install dependencies:
pip install flask


4. Run the application:
python app.py


5. Open a browser and visit:
http://127.0.0.1:5000

## Future Enhancements
- Implement better search suggestions for equipment input.
- Integrate an AI-powered feature to summarize exercise information from external sources.
- Enhance user interface and experience.
- Introduce user-specific features such as saved workouts. 
- Add more workout on JSON.

## Author
Nurul Huda
