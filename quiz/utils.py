import csv
from io import TextIOWrapper
from .models import Quiz, Question, Choice

def parse_and_create_quiz(uploaded_file, title, category, time_limit):
    quiz = Quiz.objects.create(title=title, category=category, time_limit=time_limit)
    
    filename = uploaded_file.name.lower()
    
    if filename.endswith('.csv'):
        # Expecting: Question, Option1, Option2, Option3, Option4, CorrectOption(1-4)
        file_data = TextIOWrapper(uploaded_file.file, encoding='utf-8', errors='replace')
        csv_reader = csv.reader(file_data)
        # Check if first row is a header
        first_row = next(csv_reader, None)
        if first_row and not any('question' in col.lower() for col in first_row):
            # Not a header, process it
            process_csv_row(quiz, first_row)
            
        for row in csv_reader:
            process_csv_row(quiz, row)
            
    elif filename.endswith('.txt'):
        file_data = TextIOWrapper(uploaded_file.file, encoding='utf-8', errors='replace')
        lines = [line.strip() for line in file_data if line.strip()]
        current_q = None
        options = []
        for line in lines:
            if line.startswith('Q:'):
                current_q = Question.objects.create(quiz=quiz, text=line[2:].strip(), question_type='MCQ')
                options = []
            elif current_q and line.upper().startswith(('A)', 'B)', 'C)', 'D)', 'A.', 'B.', 'C.', 'D.')):
                options.append(line[2:].strip())
            elif current_q and line.startswith('Answer:'):
                ans_letter = line.split(':')[1].strip().upper()
                letter_to_index = {'A':0, 'B':1, 'C':2, 'D':3}
                correct_idx = letter_to_index.get(ans_letter, 0)
                for i, opt in enumerate(options):
                    Choice.objects.create(question=current_q, text=opt, is_correct=(i == correct_idx))
                current_q = None
                options = []
    return quiz

def process_csv_row(quiz, row):
    if len(row) >= 6:
        question_text = row[0]
        options = row[1:5]
        try:
            correct_idx = int(row[5]) - 1
            if correct_idx < 0 or correct_idx > 3: correct_idx = 0
        except ValueError:
            correct_idx = 0
        
        q = Question.objects.create(quiz=quiz, text=question_text, question_type='MCQ')
        for i, opt in enumerate(options):
            Choice.objects.create(question=q, text=opt, is_correct=(i == correct_idx))
