-- Optional sample rows (run once via run_init.py). Safe to re-run only if table was empty or you truncate first.
INSERT INTO enquiries (
    token_number, enquiry_date, student_name, father_name, mother_name,
    student_email, student_mobile, father_mobile, mother_mobile, address,
    reference, education_qualification, education_board,
    physics_marks, chemistry_marks, mathematics_marks, cs_marks,
    total_percentage, pcm_percentage, course_preferences
) VALUES
(
    '26/03/2026/1001', '2026-03-26', 'ALEX RUSSO', 'JERRY RUSSO', 'THERESA RUSSO',
    'alex.russo@example.com', '9876543210', '9876543211', '9876543212', '#123 Waverly Place, New York',
    'Website', '12th', 'CBSE',
    85.5, 88.0, 92.0, 95.0,
    90.1, 91.8, '["BE Computer Science and Engineering", "BE Information Science and Engineering"]'::jsonb
),
(
    '26/03/2026/1002', '2026-03-26', 'JUSTIN RUSSO', 'JERRY RUSSO', 'THERESA RUSSO',
    'justin.russo@example.com', '9876543220', '9876543211', '9876543212', '#123 Waverly Place, New York',
    'Alumni', '12th', 'CBSE',
    95.0, 96.0, 98.0, 99.0,
    97.0, 97.3, '["BE Computer Science and Engineering (Artificial Intelligence)", "BE Computer Science and Engineering"]'::jsonb
),
(
    '26/03/2026/1003', '2026-03-26', 'MAX RUSSO', 'JERRY RUSSO', 'THERESA RUSSO',
    'max.russo@example.com', '9876543230', '9876543211', '9876543212', '#123 Waverly Place, New York',
    'Advertisement', 'Diploma', 'Karnataka',
    NULL, NULL, NULL, NULL,
    75.5, NULL, '["BE Mechanical Engineering", "BE Civil Engineering"]'::jsonb
);
