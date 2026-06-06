USE course_db;

ALTER TABLE grades 
  ADD COLUMN status ENUM('draft','published','frozen') DEFAULT 'draft' AFTER gpa,
  ADD COLUMN published_at DATETIME AFTER status;

UPDATE grades SET status = 'frozen', published_at = NOW() WHERE total_score IS NOT NULL;

CREATE TABLE IF NOT EXISTS grade_unlock_requests (
  id INT AUTO_INCREMENT PRIMARY KEY,
  grade_id INT NOT NULL,
  requester_id INT NOT NULL,
  reason TEXT NOT NULL,
  status ENUM('pending','approved','rejected') DEFAULT 'pending',
  reviewer_id INT,
  review_reason TEXT,
  reviewed_at DATETIME,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_grade_id (grade_id),
  INDEX idx_requester_id (requester_id),
  INDEX idx_status (status)
);
