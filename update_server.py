import os

file_path = r'c:\Users\rajes\Desktop\New folder (3)\GuideAspire\GuideAspire\backend\server.js'

with open(file_path, 'r', encoding='utf-8') as f:
    content = f.read()

# 1. Update Prompt
old_prompt_start = 'Generate 10 interactive multiple-choice quiz questions for kids based on the following video transcript about "${topicText}".'
new_prompt = """Generate 10 high-quality, realistic, and educational multiple-choice quiz questions for kids based on the following video transcript about "${topicText}".
      
      Guidelines:
      - Questions should be engaging and test understanding of key concepts, not just random facts.
      - Avoid overly simple or "silly" questions. Make them sound like a real teacher wrote them.
      - Ensure options are plausible.
      - The tone should be encouraging but educational.
      
      Return the result ONLY as a JSON array of objects with this structure:"""

if old_prompt_start in content:
    content = content.replace(old_prompt_start, new_prompt)
    # Also replace the next line about "engaging, simple" if it exists, but the above replace might break the exact string match if I try to match too much.
    # Let's just replace the start, and the rest of the old prompt is still there? No, that's messy.
    # Let's use a regex or just match the unique part.
    pass

# Let's try a safer replace for the prompt block.
old_block = """    const prompt = `
      Generate 10 interactive multiple-choice quiz questions for kids based on the following video transcript about "${topicText}".
      The questions should be engaging, simple, and suitable for students.
      Return the result ONLY as a JSON array of objects with this structure:
      [
        {
          "question": "Question text",
          "options": {"a": "Option A", "b": "Option B", "c": "Option C", "d": "Option D"},
          "correct_option": "a",
          "explanation": "Brief explanation"
        }
      ]
      Do not include markdown formatting like \`\`\`json. Just the JSON string.
      
      Transcript:
      ${truncatedTranscript}
    `;"""

new_block = """    const prompt = `
      Generate 10 high-quality, realistic, and educational multiple-choice quiz questions for kids based on the following video transcript about "${topicText}".
      
      Guidelines:
      - Questions should be engaging and test understanding of key concepts, not just random facts.
      - Avoid overly simple or "silly" questions. Make them sound like a real teacher wrote them.
      - Ensure options are plausible.
      - The tone should be encouraging but educational.
      
      Return the result ONLY as a JSON array of objects with this structure:
      [
        {
          "question": "Question text",
          "options": {"a": "Option A", "b": "Option B", "c": "Option C", "d": "Option D"},
          "correct_option": "a",
          "explanation": "Brief explanation"
        }
      ]
      Do not include markdown formatting like \`\`\`json. Just the JSON string.
      
      Transcript:
      ${truncatedTranscript}
    `;"""

# Normalize line endings for comparison just in case
content = content.replace('\r\n', '\n')
old_block = old_block.replace('\r\n', '\n')

if old_block in content:
    content = content.replace(old_block, new_block)
else:
    print("Prompt block not found exactly.")
    # Fallback: try to find the start and end
    start_marker = 'const prompt = `'
    end_marker = '${truncatedTranscript}\n    `;'
    start_idx = content.find(start_marker)
    end_idx = content.find(end_marker)
    
    if start_idx != -1 and end_idx != -1:
        # Check if it's the right block (inside generateQuizFromVideo)
        # Assuming only one such block
        end_idx += len(end_marker)
        content = content[:start_idx] + new_block + content[end_idx:]
        print("Replaced prompt using markers.")

# 2. Update Quiz Link
search_str = """await upsertQuizWithQuestions(dayId, language, {
  title,
  description: `Auto-generated quiz for ${topicText}`,
  video_language: preferredVideo?.language || null,
  video_id: preferredVideo?.youtube_id || null,
  questions
});"""

replace_str = """await upsertQuizWithQuestions(dayId, language, {
  title,
  description: `Auto-generated quiz for ${topicText}`,
  video_language: preferredVideo?.language || null,
  video_id: preferredVideo?.youtube_id || null,
  questions
});

  // Update the day's quiz_link to point to the student quiz page
  // URL format: /student-quiz?dayId={dayId}&language={language}
  const studentQuizLink = `/student-quiz?dayId=${dayId}&language=${language}`;
  await pool.query('UPDATE days SET quiz_link = ? WHERE id = ?', [studentQuizLink, dayId]);"""

# Normalize whitespace for search
# This is hard because indentation might vary.
# Let's search for the function call start and end.

if search_str.replace('\r\n', '\n') in content:
    content = content.replace(search_str.replace('\r\n', '\n'), replace_str)
    print("Replaced quiz link update.")
else:
    print("Quiz link block not found exactly.")
    # Try to find just the upsert call end
    marker = "questions\n});"
    if marker in content:
        # Check context
        idx = content.find(marker)
        # Ensure it's inside autoGenerateQuizForDay
        # This is risky if multiple calls exist.
        # But upsertQuizWithQuestions is likely called once here.
        
        # Let's try to match the lines more loosely
        pass

with open(file_path, 'w', encoding='utf-8') as f:
    f.write(content)

print("Done.")
