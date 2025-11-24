/*
 Navicat Premium Data Transfer

 Source Server         : localhost_3306
 Source Server Type    : MySQL
 Source Server Version : 80041 (8.0.41)
 Source Host           : localhost:3306
 Source Schema         : volunteer_and_charity_platform

 Target Server Type    : MySQL
 Target Server Version : 80041 (8.0.41)
 File Encoding         : 65001

 Date: 12/05/2025 11:18:37
*/

SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;

-- ----------------------------
-- Table structure for admins
-- ----------------------------
DROP TABLE IF EXISTS `admins`;
CREATE TABLE `admins`  (
  `admin_id` int NOT NULL,
  `first_name` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_bg_0900_ai_ci NOT NULL,
  `last_name` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_bg_0900_ai_ci NOT NULL,
  `phone_number` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_bg_0900_ai_ci NULL DEFAULT NULL,
  PRIMARY KEY (`admin_id`) USING BTREE,
  CONSTRAINT `admins_fk_1` FOREIGN KEY (`admin_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB CHARACTER SET = utf8mb4 COLLATE = utf8mb4_bg_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of admins
-- ----------------------------
INSERT INTO `admins` VALUES (3, 'A', 'B', '123');

-- ----------------------------
-- Table structure for charities
-- ----------------------------
DROP TABLE IF EXISTS `charities`;
CREATE TABLE `charities`  (
  `charity_id` int NOT NULL,
  `organization_name` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_bg_0900_ai_ci NOT NULL,
  `contact_person` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_bg_0900_ai_ci NOT NULL,
  `phone_number` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_bg_0900_ai_ci NULL DEFAULT NULL,
  `address` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_bg_0900_ai_ci NULL DEFAULT NULL,
  `description` text CHARACTER SET utf8mb4 COLLATE utf8mb4_bg_0900_ai_ci NULL,
  `website` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_bg_0900_ai_ci NULL DEFAULT NULL,
  PRIMARY KEY (`charity_id`) USING BTREE,
  CONSTRAINT `charities_fk_1` FOREIGN KEY (`charity_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB CHARACTER SET = utf8mb4 COLLATE = utf8mb4_bg_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of charities
-- ----------------------------
INSERT INTO `charities` VALUES (2, 'CDUT', 'L5C3', '12345678', 'None.', 'None.', 'https://student.zy.cdut.edu.cn');

-- ----------------------------
-- Table structure for events
-- ----------------------------
DROP TABLE IF EXISTS `events`;
CREATE TABLE `events`  (
  `event_id` int NOT NULL AUTO_INCREMENT,
  `title` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_bg_0900_ai_ci NOT NULL,
  `description` text CHARACTER SET utf8mb4 COLLATE utf8mb4_bg_0900_ai_ci NOT NULL,
  `cause` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_bg_0900_ai_ci NOT NULL,
  `location` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_bg_0900_ai_ci NOT NULL,
  `start_datetime` datetime NOT NULL,
  `end_datetime` datetime NOT NULL,
  `max_volunteers` int NOT NULL,
  `status` enum('pending','approved','rejected','completed') CHARACTER SET utf8mb4 COLLATE utf8mb4_bg_0900_ai_ci NOT NULL DEFAULT 'pending',
  `charity_id` int NOT NULL,
  `creation_date` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `skills` text CHARACTER SET utf8mb4 COLLATE utf8mb4_bg_0900_ai_ci NULL,
  PRIMARY KEY (`event_id`) USING BTREE,
  INDEX `charity_id`(`charity_id` ASC) USING BTREE,
  CONSTRAINT `events_fk_1` FOREIGN KEY (`charity_id`) REFERENCES `charities` (`charity_id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 14 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_bg_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of events
-- ----------------------------
INSERT INTO `events` VALUES (8, 'Feeding animals in the zoo', '123', 'animals', 'Shanghai', '2025-05-08 21:57:00', '2025-05-11 21:57:00', 30, 'approved', 2, '2025-05-05 21:59:07', '1233');
INSERT INTO `events` VALUES (10, '123', '1', 'education', '123', '2025-05-09 21:35:00', '2025-05-16 21:35:00', 123, 'pending', 2, '2025-05-10 21:35:50', '');
INSERT INTO `events` VALUES (11, 'Elderly Care Program', '1212', 'health', '3', '2025-05-07 21:42:00', '2025-05-09 21:42:00', 3, 'pending', 2, '2025-05-10 21:42:38', '21212');
INSERT INTO `events` VALUES (12, 'Clean up the eighth teaching building', 'sddada', 'poverty', 'Chengdu University of technology', '2025-05-22 21:44:00', '2025-05-25 21:44:00', 555, 'approved', 2, '2025-05-10 21:44:57', 'ddsdfs');
INSERT INTO `events` VALUES (13, 'Teaching children in impoverished areas', 'gkgkgkkg', 'environment', 'Beijing', '2025-05-27 21:45:00', '2025-05-30 21:45:00', 4545443, 'approved', 2, '2025-05-10 21:45:56', '');

-- ----------------------------
-- Table structure for registrations
-- ----------------------------
DROP TABLE IF EXISTS `registrations`;
CREATE TABLE `registrations`  (
  `registration_id` int NOT NULL AUTO_INCREMENT,
  `user_id` int NOT NULL,
  `event_id` int NOT NULL,
  `registration_date` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `status` enum('pending','approved','rejected') CHARACTER SET utf8mb4 COLLATE utf8mb4_bg_0900_ai_ci NOT NULL DEFAULT 'pending',
  PRIMARY KEY (`registration_id`) USING BTREE,
  INDEX `user_id`(`user_id` ASC) USING BTREE,
  INDEX `event_id`(`event_id` ASC) USING BTREE,
  CONSTRAINT `registrations_fk_1` FOREIGN KEY (`user_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE ON UPDATE RESTRICT,
  CONSTRAINT `registrations_fk_2` FOREIGN KEY (`event_id`) REFERENCES `events` (`event_id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 6 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_bg_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of registrations
-- ----------------------------
INSERT INTO `registrations` VALUES (5, 1, 8, '2025-05-10 20:32:29', 'approved');

-- ----------------------------
-- Table structure for resources
-- ----------------------------
DROP TABLE IF EXISTS `resources`;
CREATE TABLE `resources`  (
  `resource_id` int NOT NULL AUTO_INCREMENT,
  `event_id` int NOT NULL,
  `file_path` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_bg_0900_ai_ci NOT NULL,
  PRIMARY KEY (`resource_id`) USING BTREE,
  INDEX `event_id`(`event_id` ASC) USING BTREE,
  CONSTRAINT `resources_fk_1` FOREIGN KEY (`event_id`) REFERENCES `events` (`event_id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB AUTO_INCREMENT = 61 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_bg_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of resources
-- ----------------------------
INSERT INTO `resources` VALUES (55, 11, 'static/uploads\\event_11\\cpp_week4_.docx');
INSERT INTO `resources` VALUES (56, 11, 'static/uploads\\event_11\\cpp_week6_.docx');
INSERT INTO `resources` VALUES (57, 11, 'static/uploads\\event_11\\cpp_week7_.docx');
INSERT INTO `resources` VALUES (58, 12, 'static/uploads\\event_12\\cpp_week6_.docx');
INSERT INTO `resources` VALUES (60, 12, 'static/uploads\\event_12\\cpp_week8_.docx');

-- ----------------------------
-- Table structure for users
-- ----------------------------
DROP TABLE IF EXISTS `users`;
CREATE TABLE `users`  (
  `user_id` int NOT NULL AUTO_INCREMENT,
  `user_name` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_bg_0900_ai_ci NOT NULL,
  `password_hash` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_bg_0900_ai_ci NOT NULL,
  `email` varchar(100) CHARACTER SET utf8mb4 COLLATE utf8mb4_bg_0900_ai_ci NOT NULL,
  `user_type` enum('volunteer','charity','admin') CHARACTER SET utf8mb4 COLLATE utf8mb4_bg_0900_ai_ci NOT NULL,
  `registration_date` datetime NOT NULL DEFAULT CURRENT_TIMESTAMP,
  `is_disabled` tinyint(1) NOT NULL DEFAULT 0,
  PRIMARY KEY (`user_id`) USING BTREE,
  UNIQUE INDEX `user_name`(`user_name` ASC) USING BTREE,
  UNIQUE INDEX `email`(`email` ASC) USING BTREE
) ENGINE = InnoDB AUTO_INCREMENT = 4 CHARACTER SET = utf8mb4 COLLATE = utf8mb4_bg_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of users
-- ----------------------------
INSERT INTO `users` VALUES (1, 'Tommy', 'scrypt:32768:8:1$Mvx7KGNxeXio1DUI$4944968894ad263d9b94eb256ae7e7133099a432815dc9ba0595cb8c5d374e812007966e63f12d9268ef9de3e86f70c5113f7579b1acab5071703a32c34cf257', '3496899538@qq.com', 'volunteer', '2025-03-19 19:47:28', 0);
INSERT INTO `users` VALUES (2, '1', 'scrypt:32768:8:1$tBhr25OaUBB2nitA$1ced38644270f67bca960de85454ba08d751d3a2ff0c45f3b79dff8ba1adec95ba5037ff4ad35ca5fc57ad60ee9cbb1126996231e6c3084300a1348646174563', 'tang.yiming@student.zy.cdut.edu.cn', 'charity', '2025-03-19 21:08:21', 0);
INSERT INTO `users` VALUES (3, 'admin', 'scrypt:32768:8:1$4egzKk0Y70AudoEU$6e14c102ca04dae1bb0f8a12ae41beed07211ff3798c73a5a9a8a8c13415237e6c55504b547c4c8f651cc68a9a56dc36eb553a7e17813abdb798c40ad8296082', 'admin@gmail.com', 'admin', '2025-03-23 20:51:50', 0);

-- ----------------------------
-- Table structure for volunteers
-- ----------------------------
DROP TABLE IF EXISTS `volunteers`;
CREATE TABLE `volunteers`  (
  `volunteer_id` int NOT NULL,
  `first_name` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_bg_0900_ai_ci NOT NULL,
  `last_name` varchar(50) CHARACTER SET utf8mb4 COLLATE utf8mb4_bg_0900_ai_ci NOT NULL,
  `phone_number` varchar(20) CHARACTER SET utf8mb4 COLLATE utf8mb4_bg_0900_ai_ci NULL DEFAULT NULL,
  `address` varchar(255) CHARACTER SET utf8mb4 COLLATE utf8mb4_bg_0900_ai_ci NULL DEFAULT NULL,
  `skills` text CHARACTER SET utf8mb4 COLLATE utf8mb4_bg_0900_ai_ci NULL,
  `total_hours` int NOT NULL DEFAULT 0,
  PRIMARY KEY (`volunteer_id`) USING BTREE,
  CONSTRAINT `volunteers_fk_1` FOREIGN KEY (`volunteer_id`) REFERENCES `users` (`user_id`) ON DELETE CASCADE ON UPDATE RESTRICT
) ENGINE = InnoDB CHARACTER SET = utf8mb4 COLLATE = utf8mb4_bg_0900_ai_ci ROW_FORMAT = Dynamic;

-- ----------------------------
-- Records of volunteers
-- ----------------------------
INSERT INTO `volunteers` VALUES (1, 'tang', 'yiming', '1111122222', 'None.', 'Play basketball！', 0);

SET FOREIGN_KEY_CHECKS = 1;
