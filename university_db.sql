-- phpMyAdmin SQL Dump
-- version 5.2.1
-- https://www.phpmyadmin.net/
--
-- Host: 127.0.0.1
-- Generation Time: Dec 29, 2025 at 10:37 AM
-- Server version: 10.4.32-MariaDB
-- PHP Version: 8.2.12

SET SQL_MODE = "NO_AUTO_VALUE_ON_ZERO";
START TRANSACTION;
SET time_zone = "+00:00";


/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;

--
-- Database: `university_db`
--

-- --------------------------------------------------------

--
-- Table structure for table `chat_history`
--

CREATE TABLE `chat_history` (
  `id` int(11) NOT NULL,
  `user_id` int(11) NOT NULL,
  `message` text NOT NULL,
  `response` text NOT NULL,
  `intent` varchar(50) DEFAULT NULL,
  `confidence` float DEFAULT NULL,
  `source` varchar(20) DEFAULT NULL,
  `timestamp` datetime DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `chat_history`
--

INSERT INTO `chat_history` (`id`, `user_id`, `message`, `response`, `intent`, `confidence`, `source`, `timestamp`) VALUES
(190, 24, 'my gpa', '**📊 Your GPA Information**\n\n**Name:** Ephrem\n**Student ID:** DBU005\n**Department:** Information Technology\n**Current Year:** Year 4\n\n**GPA:** 3.50\n\n*Keep up the good work!* 🎓', 'my_gpa', 0.696605, 'ml', '2025-12-29 07:19:31'),
(191, 24, 'next course', '**📚 Next Semester Courses**\n\n**Name:** Ephrem\n**Department:** Information Technology\n**Year:** Year 4 | **Sem:** II\n\n**cs002** - C#\n   📊 Credits: 5 | 👨‍🏫 Instructor: who are you\n\n**Summary:**\n• Total Courses: 1\n• Total Credit Hours: 5', 'my_courses', 0.993624, 'ml', '2025-12-29 08:24:04');

-- --------------------------------------------------------

--
-- Table structure for table `exam_period`
--

CREATE TABLE `exam_period` (
  `id` int(11) NOT NULL,
  `exam_type` varchar(20) DEFAULT NULL,
  `start_date` date NOT NULL,
  `end_date` date NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `exam_period`
--

INSERT INTO `exam_period` (`id`, `exam_type`, `start_date`, `end_date`) VALUES
(1, 'midterm', '2025-12-08', '2025-12-31'),
(2, 'final', '2025-12-27', '2025-12-31');

-- --------------------------------------------------------

--
-- Table structure for table `exam_schedule`
--

CREATE TABLE `exam_schedule` (
  `id` int(11) NOT NULL,
  `department` varchar(100) DEFAULT NULL,
  `year` varchar(20) DEFAULT NULL,
  `semester` varchar(20) DEFAULT NULL,
  `course_code` varchar(20) DEFAULT NULL,
  `course_name` varchar(100) DEFAULT NULL,
  `exam_type` varchar(20) DEFAULT NULL,
  `exam_date` date DEFAULT NULL,
  `exam_time` varchar(20) DEFAULT NULL,
  `location` varchar(100) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

--
-- Dumping data for table `exam_schedule`
--

INSERT INTO `exam_schedule` (`id`, `department`, `year`, `semester`, `course_code`, `course_name`, `exam_type`, `exam_date`, `exam_time`, `location`) VALUES
(5, 'Software Engineering', 'Year 2', 'I', 'SE201', 'Object Oriented Programming', 'Midterm', '2025-11-14', '10:00 AM', 'Lab 4'),
(6, 'Software Engineering', 'Year 2', 'I', 'SE202', 'Software Requirements', 'Final', '2025-12-24', '02:00 PM', 'Main Auditorium'),
(26, 'Information Technology', 'Year 4', 'I', 'CS001', 'tomasa@gmail.com', 'midterm', '2025-12-29', '09:00:00', ''),
(27, 'Computer Science', 'Year 1', 'I', 'cs02', 'cs', 'final', '2025-12-29', '09:00:00', '');

-- --------------------------------------------------------

--
-- Table structure for table `student_data`
--

CREATE TABLE `student_data` (
  `id` int(11) NOT NULL,
  `student_id` varchar(20) DEFAULT NULL,
  `full_name` varchar(100) DEFAULT NULL,
  `email` varchar(120) DEFAULT NULL,
  `gpa` float DEFAULT NULL,
  `fees_due` int(11) DEFAULT NULL,
  `courses` varchar(200) DEFAULT NULL,
  `next_exam` varchar(100) DEFAULT NULL,
  `department` varchar(50) DEFAULT NULL,
  `current_year` varchar(20) DEFAULT NULL,
  `current_semester` varchar(10) DEFAULT NULL,
  `age` int(11) DEFAULT 0,
  `sex` varchar(20) DEFAULT 'Not Specified'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `student_data`
--

INSERT INTO `student_data` (`id`, `student_id`, `full_name`, `email`, `gpa`, `fees_due`, `courses`, `next_exam`, `department`, `current_year`, `current_semester`, `age`, `sex`) VALUES
(11, 'DBU002', 'Muluget', 'mulegeat@gmail.com', 3.6, 0, NULL, NULL, 'Computer Science', 'Year 1', 'I', 18, 'Male'),
(12, 'DBU003', 'Awoke', 'tomas@gmail.com', 0, 0, NULL, NULL, 'Information Technology', 'Year 1', 'I', 18, 'Male'),
(13, 'DBU004', 'lake awraris', 'tomasa@gmail.com', 3.66, 0, NULL, NULL, 'Computer Science', 'Year 1', 'I', 18, 'Male'),
(14, 'DBU005', 'Ephrem', 'ephrem@gmail.com', 3.5, 0, NULL, NULL, 'Information Technology', 'Year 4', 'I', 18, 'Not Specified');

-- --------------------------------------------------------

--
-- Table structure for table `unanswered_query`
--

CREATE TABLE `unanswered_query` (
  `id` int(11) NOT NULL,
  `question` varchar(200) NOT NULL,
  `count` int(11) DEFAULT NULL,
  `timestamp` datetime DEFAULT NULL,
  `resolved` tinyint(1) DEFAULT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `unanswered_query`
--

INSERT INTO `unanswered_query` (`id`, `question`, `count`, `timestamp`, `resolved`) VALUES
(2, 'When are exam dates?', 1, '2025-12-15 18:48:39', 1),
(16, 'd', 2, '2025-12-16 19:59:29', 1),
(17, 'df', 1, '2025-12-16 19:59:31', 1),
(26, 'when will start mid', 1, '2025-12-19 10:35:22', 1),
(29, 'ff', 1, '2025-12-27 17:32:43', 1),
(30, 'ffgf', 1, '2025-12-27 17:32:44', 1),
(41, 'awoke', 1, '2025-12-28 10:50:07', 1);

-- --------------------------------------------------------

--
-- Table structure for table `user`
--

CREATE TABLE `user` (
  `id` int(11) NOT NULL,
  `student_id` varchar(20) DEFAULT NULL,
  `name` varchar(100) NOT NULL,
  `email` varchar(120) NOT NULL,
  `password_hash` varchar(255) DEFAULT NULL,
  `department` varchar(100) DEFAULT NULL,
  `year` varchar(20) DEFAULT NULL,
  `age` int(11) DEFAULT NULL,
  `sex` varchar(10) DEFAULT NULL,
  `username` varchar(50) DEFAULT NULL,
  `is_admin` tinyint(1) DEFAULT 0,
  `role` varchar(20) DEFAULT 'student'
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

--
-- Dumping data for table `user`
--

INSERT INTO `user` (`id`, `student_id`, `name`, `email`, `password_hash`, `department`, `year`, `age`, `sex`, `username`, `is_admin`, `role`) VALUES
(8, 'ADMIN001', 'Administrator', 'admin@university.edu', 'scrypt:32768:8:1$3lZtipmSuiookRnI$76b439e8e454bd556da5bec1f424921fe54f1bc966ed1e44510c4a7732229c0e4d312816b90f47d57591e52bc9b651fbfc4bbc3930c97ecacffa530bf49ec623', 'Administration', 'N/A', NULL, NULL, 'admin', 1, 'college_admin'),
(21, 'DBU002', 'Muluget', 'mulegeat@gmail.com', 'scrypt:32768:8:1$IUYnlDvPaU72foFJ$0ea284354ae23cf512dcde4e0ab74dc0ca533b865347312acc091c5172598a6c0e82b5a686150cddd1a323cbce4f1007174094c229083eff33e842476772a40d', 'Computer Science', 'Year 1', 18, 'Male', 'awoke1234', 0, 'student'),
(22, 'DBU003', 'Awoke', 'tomas@gmail.com', 'scrypt:32768:8:1$Wcr7GrZIwNZTyVEd$10443304a188b68725ec8ff6314e86081ba21e02f9d7bf6551b0316dc1020c01803a5ab97ab8ca0a1eb02fca0f06f8ae8e08bcaf306ea0cf6a38c253cd632d37', 'Information Technology', 'Year 1', 18, 'Male', 'awoke12345', 0, 'student'),
(23, 'DBU004', 'lake awraris', 'tomasa@gmail.com', 'scrypt:32768:8:1$OzYt6TbiH4R1Rujy$2941d6fed299b10b375f8ffa46509d1e3a6af04856c500dc50d219cdf7435a536343eb2e05d8e4a97eb3dbfc10112acee919d5b9792afd7aadf23db8a2667f9e', 'Computer Science', 'Year 1', 18, 'Male', 'tomasa@gmail.com', 0, 'student'),
(24, 'DBU005', 'Ephrem', 'ephrem@gmail.com', 'scrypt:32768:8:1$eC8OqyjlOOYmx3c0$9c56f813d62182ee1dbffb989892c2bef04d04f902d5c78c83be3454056a3d68f93e5fb59d825da3e0c44aa6185f6237ac8c2dbe0dae5ff4ebb4e7c3dcb4faa9', 'Information Technology', 'Year 4', 18, 'Not Specif', 'Ephrem@gmail.com', 0, 'student');

--
-- Indexes for dumped tables
--

--
-- Indexes for table `chat_history`
--
ALTER TABLE `chat_history`
  ADD PRIMARY KEY (`id`),
  ADD KEY `user_id` (`user_id`);

--
-- Indexes for table `exam_period`
--
ALTER TABLE `exam_period`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `exam_type` (`exam_type`);

--
-- Indexes for table `exam_schedule`
--
ALTER TABLE `exam_schedule`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `student_data`
--
ALTER TABLE `student_data`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `student_id` (`student_id`);

--
-- Indexes for table `unanswered_query`
--
ALTER TABLE `unanswered_query`
  ADD PRIMARY KEY (`id`);

--
-- Indexes for table `user`
--
ALTER TABLE `user`
  ADD PRIMARY KEY (`id`),
  ADD UNIQUE KEY `email` (`email`),
  ADD UNIQUE KEY `student_id` (`student_id`),
  ADD UNIQUE KEY `username` (`username`);

--
-- AUTO_INCREMENT for dumped tables
--

--
-- AUTO_INCREMENT for table `chat_history`
--
ALTER TABLE `chat_history`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=192;

--
-- AUTO_INCREMENT for table `exam_period`
--
ALTER TABLE `exam_period`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=3;

--
-- AUTO_INCREMENT for table `exam_schedule`
--
ALTER TABLE `exam_schedule`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=28;

--
-- AUTO_INCREMENT for table `student_data`
--
ALTER TABLE `student_data`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=15;

--
-- AUTO_INCREMENT for table `unanswered_query`
--
ALTER TABLE `unanswered_query`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=64;

--
-- AUTO_INCREMENT for table `user`
--
ALTER TABLE `user`
  MODIFY `id` int(11) NOT NULL AUTO_INCREMENT, AUTO_INCREMENT=25;

--
-- Constraints for dumped tables
--

--
-- Constraints for table `chat_history`
--
ALTER TABLE `chat_history`
  ADD CONSTRAINT `chat_history_ibfk_1` FOREIGN KEY (`user_id`) REFERENCES `user` (`id`);
COMMIT;

/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
