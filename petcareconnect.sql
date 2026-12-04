CREATE DATABASE IF NOT EXISTS petcareconnect;
USE petcareconnect;

SET FOREIGN_KEY_CHECKS = 0;

CREATE TABLE `availability` (
  `AvailabilityID` int(11) NOT NULL AUTO_INCREMENT,
  `ProviderID` int(11) NOT NULL,
  `DayOfWeek` enum('Monday','Tuesday','Wednesday','Thursday','Friday','Saturday','Sunday') NOT NULL,
  `StartTime` time NOT NULL,
  `EndTime` time NOT NULL,
  PRIMARY KEY (`AvailabilityID`),
  KEY `ProviderID` (`ProviderID`),
  CONSTRAINT `availability_ibfk_1` FOREIGN KEY (`ProviderID`) REFERENCES `provider` (`ProviderID`),
  CONSTRAINT `CONSTRAINT_1` CHECK (`EndTime` > `StartTime`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `booking` (
  `BookingID` int(11) NOT NULL AUTO_INCREMENT,
  `ClientID` int(11) NOT NULL,
  `ProviderID` int(11) NOT NULL,
  `PetID` int(11) NOT NULL,
  `ServiceID` int(11) NOT NULL,
  `StartDateTime` datetime NOT NULL,
  `EndDateTime` datetime NOT NULL,
  `IsRecurring` tinyint(1) DEFAULT 0,
  `RecurrencePattern` varchar(100) DEFAULT NULL,
  `Status` enum('Pending','Confirmed','Completed','Cancelled') NOT NULL DEFAULT 'Pending',
  PRIMARY KEY (`BookingID`),
  KEY `ClientID` (`ClientID`),
  KEY `PetID` (`PetID`),
  KEY `ServiceID` (`ServiceID`),
  KEY `ProviderID` (`ProviderID`,`ServiceID`),
  CONSTRAINT `booking_ibfk_1` FOREIGN KEY (`ClientID`) REFERENCES `client` (`ClientID`),
  CONSTRAINT `booking_ibfk_2` FOREIGN KEY (`ProviderID`) REFERENCES `provider` (`ProviderID`),
  CONSTRAINT `booking_ibfk_3` FOREIGN KEY (`PetID`) REFERENCES `pet` (`PetID`),
  CONSTRAINT `booking_ibfk_4` FOREIGN KEY (`ServiceID`) REFERENCES `service` (`ServiceID`),
  CONSTRAINT `booking_ibfk_5` FOREIGN KEY (`ProviderID`, `ServiceID`) REFERENCES `providerservice` (`ProviderID`, `ServiceID`),
  CONSTRAINT `CONSTRAINT_1` CHECK (`EndDateTime` > `StartDateTime`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `client` (
  `ClientID` int(11) NOT NULL AUTO_INCREMENT,
  `FirstName` varchar(50) NOT NULL,
  `LastName` varchar(50) NOT NULL,
  `Email` varchar(100) NOT NULL,
  `Phone` varchar(20) NOT NULL,
  `Address` varchar(255) DEFAULT NULL,
  `PasswordHash` varchar(255) NOT NULL,
  PRIMARY KEY (`ClientID`),
  UNIQUE KEY `Email` (`Email`),
  UNIQUE KEY `Phone` (`Phone`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `pet` (
  `PetID` int(11) NOT NULL AUTO_INCREMENT,
  `ClientID` int(11) NOT NULL,
  `Name` varchar(50) NOT NULL,
  `Species` varchar(50) NOT NULL,
  `Breed` varchar(50) DEFAULT NULL,
  `Age` int(11) DEFAULT NULL CHECK (`Age` >= 0),
  `MedicalNeeds` text DEFAULT NULL,
  `TemperamentNotes` text DEFAULT NULL,
  PRIMARY KEY (`PetID`),
  KEY `ClientID` (`ClientID`),
  CONSTRAINT `pet_ibfk_1` FOREIGN KEY (`ClientID`) REFERENCES `client` (`ClientID`)
) ENGINE=InnoDB AUTO_INCREMENT=2 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `provider` (
  `ProviderID` int(11) NOT NULL AUTO_INCREMENT,
  `FirstName` varchar(50) NOT NULL,
  `LastName` varchar(50) NOT NULL,
  `Email` varchar(100) NOT NULL,
  `Phone` varchar(20) NOT NULL,
  `Bio` text DEFAULT NULL,
  `ServiceArea` varchar(100) DEFAULT NULL,
  `HourlyRate` decimal(8,2) DEFAULT NULL CHECK (`HourlyRate` >= 0),
  `ProfilePhoto` varchar(255) DEFAULT NULL,
  `PasswordHash` varchar(255) NOT NULL,
  PRIMARY KEY (`ProviderID`),
  UNIQUE KEY `Email` (`Email`),
  UNIQUE KEY `Phone` (`Phone`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `providerservice` (
  `ProviderID` int(11) NOT NULL,
  `ServiceID` int(11) NOT NULL,
  PRIMARY KEY (`ProviderID`,`ServiceID`),
  KEY `ServiceID` (`ServiceID`),
  CONSTRAINT `providerservice_ibfk_1` FOREIGN KEY (`ProviderID`) REFERENCES `provider` (`ProviderID`),
  CONSTRAINT `providerservice_ibfk_2` FOREIGN KEY (`ServiceID`) REFERENCES `service` (`ServiceID`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `review` (
  `ReviewID` int(11) NOT NULL AUTO_INCREMENT,
  `BookingID` int(11) NOT NULL,
  `ReviewerType` enum('Client','Provider') NOT NULL,
  `Rating` int(11) NOT NULL CHECK (`Rating` between 1 and 5),
  `Comments` text DEFAULT NULL,
  `ReviewDate` datetime DEFAULT current_timestamp(),
  PRIMARY KEY (`ReviewID`),
  UNIQUE KEY `BookingID` (`BookingID`,`ReviewerType`),
  CONSTRAINT `review_ibfk_1` FOREIGN KEY (`BookingID`) REFERENCES `booking` (`BookingID`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

CREATE TABLE `service` (
  `ServiceID` int(11) NOT NULL AUTO_INCREMENT,
  `ServiceName` varchar(100) NOT NULL,
  `Description` text DEFAULT NULL,
  `BasePrice` decimal(8,2) NOT NULL CHECK (`BasePrice` >= 0),
  `Duration` int(11) NOT NULL CHECK (`Duration` > 0),
  `ServiceType` varchar(50) NOT NULL,
  PRIMARY KEY (`ServiceID`),
  UNIQUE KEY `ServiceName` (`ServiceName`)
) ENGINE=InnoDB AUTO_INCREMENT=5 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_general_ci;

SET FOREIGN_KEY_CHECKS = 1;
