CREATE DATABASE IF NOT EXISTS course_db DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE course_db;

CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  username VARCHAR(50) NOT NULL UNIQUE,
  password VARCHAR(255) NOT NULL,
  real_name VARCHAR(50),
  student_id VARCHAR(50) UNIQUE,
  phone VARCHAR(20),
  email VARCHAR(100),
  role ENUM('admin','teacher','student') DEFAULT 'student',
  is_active BOOLEAN DEFAULT TRUE,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS courses (
  id INT AUTO_INCREMENT PRIMARY KEY,
  code VARCHAR(20) NOT NULL UNIQUE,
  name VARCHAR(100) NOT NULL,
  description TEXT,
  credit DECIMAL(3,1) DEFAULT 2.0,
  capacity INT DEFAULT 50,
  enrolled INT DEFAULT 0,
  teacher_id INT,
  schedule_day VARCHAR(20),
  schedule_time VARCHAR(50),
  location VARCHAR(100),
  status ENUM('open','closed','full') DEFAULT 'open',
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS enrollments (
  id INT AUTO_INCREMENT PRIMARY KEY,
  student_id INT,
  course_id INT,
  status ENUM('enrolled','dropped','completed') DEFAULT 'enrolled',
  enrolled_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  dropped_at DATETIME,
  UNIQUE KEY uix_student_course (student_id, course_id)
);

CREATE TABLE IF NOT EXISTS grades (
  id INT AUTO_INCREMENT PRIMARY KEY,
  student_id INT,
  course_id INT,
  enrollment_id INT,
  regular_score DECIMAL(5,2),
  midterm_score DECIMAL(5,2),
  final_score DECIMAL(5,2),
  total_score DECIMAL(5,2),
  gpa DECIMAL(3,2),
  status ENUM('draft','published','frozen') DEFAULT 'draft',
  published_at DATETIME,
  created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
  updated_at DATETIME DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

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

INSERT INTO users (username, password, real_name, student_id, role, is_active) VALUES
('admin', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewKyNiAYMyzJ/I1K', '管理员', NULL, 'admin', TRUE),
('teacher1', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewKyNiAYMyzJ/I1K', '张教授', 'T001', 'teacher', TRUE),
('teacher2', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewKyNiAYMyzJ/I1K', '李副教授', 'T002', 'teacher', TRUE),
('student1', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewKyNiAYMyzJ/I1K', '王同学', '2021001', 'student', TRUE),
('student2', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewKyNiAYMyzJ/I1K', '赵同学', '2021002', 'student', TRUE);

INSERT INTO courses (code, name, description, credit, capacity, teacher_id, schedule_day, schedule_time, location, status) VALUES
('CS101', '数据结构', '计算机基础课程', 4.0, 60, 1, '周一', '08:00-09:40', '教学楼A301', 'open'),
('CS201', '操作系统', '系统级编程', 4.0, 50, 1, '周二', '10:00-11:40', '教学楼A302', 'open'),
('MATH101', '高等数学', '微积分与级数', 5.0, 100, 2, '周一', '14:00-15:40', '教学楼B101', 'open'),
('MATH201', '线性代数', '矩阵与向量空间', 3.0, 80, 2, '周三', '08:00-09:40', '教学楼B102', 'open'),
('ENG101', '大学英语', '英语综合能力', 2.0, 50, 2, '周四', '10:00-11:40', '外语楼C201', 'open'),
('PHY101', '大学物理', '力学与电磁学', 4.0, 60, 1, '周五', '14:00-15:40', '实验楼D101', 'open');
