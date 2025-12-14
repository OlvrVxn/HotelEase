CREATE TABLE User (
         id <type>,
  fullname varchar (100),
  email varchar (100),
  password varchar (200),
  role varchar (20),
  created_at datetime,
  PRIMARY KEY (       id)
);

CREATE TABLE FeedBack (
         id <type>,
  user_id FK → User.id,
  room_id FK → Room.id,
  rating integer,
  comment varchar (200),
  created_at datetime,
  PRIMARY KEY (       id),
  FOREIGN KEY (room_id)
      REFERENCES User`(created_at`)
);

CREATE TABLE Room (
         id <type>,
  number varchar (100),
  type varchar (100),
  description varchar (200),
  price_per_nigth varchar (20),
  status datetime,
  created_at datetime,
  PRIMARY KEY (       id)
);

CREATE TABLE InventoryItem (
         id <type>,
  name varchar (100),
  quantity integer,
  room_id FK  → Room.id, nullable,
  created_at datetime,
  PRIMARY KEY (       id),
  FOREIGN KEY (name)
      REFERENCES Room`(type`)
);

CREATE TABLE Notification (
         id <type>,
  message varchar (200),
  reserved_time datetime,
  role_target varchar (20),
  created_at datetime,
  PRIMARY KEY (       id)
);

CREATE TABLE Reservation (
         id <type>,
  user_id FK → User.id,
  room_id FK → Room.id,
  check_in date,
  check_out date,
  total_amount integer,
  status varchar(20),
  created_at datetime,
  PRIMARY KEY (       id),
  FOREIGN KEY (check_in)
      REFERENCES Room`(type`),
  FOREIGN KEY (check_in)
      REFERENCES User`(email`)
);

INSERT INTO User (fullname, email, password, role, created_at) VALUES
('Juan Dela Cruz','juan1@mail.com','pwd1hash','customer',NOW()),
('Maria Santos','maria2@mail.com','pwd2hash','customer',NOW()),
('Pedro Reyes','pedro3@mail.com','pwd3hash','customer',NOW()),
('Ana Lopez','ana4@mail.com','pwd4hash','customer',NOW()),
('Mark Tan','mark5@mail.com','pwd5hash','customer',NOW()),
('Liza Cruz','liza6@mail.com','pwd6hash','customer',NOW()),
('James Uy','james7@mail.com','pwd7hash','customer',NOW()),
('Paolo Lim','paolo8@mail.com','pwd8hash','customer',NOW()),
('Kim Chua','kim9@mail.com','pwd9hash','customer',NOW()),
('Rhea Flores','rhea10@mail.com','pwd10hash','customer',NOW()),
('Noel Garcia','noel11@mail.com','pwd11hash','staff',NOW()),
('Grace Ramos','grace12@mail.com','pwd12hash','staff',NOW()),
('Leo Mendoza','leo13@mail.com','pwd13hash','staff',NOW()),
('Nina Torres','nina14@mail.com','pwd14hash','staff',NOW()),
('Arvin Castro','arvin15@mail.com','pwd15hash','staff',NOW()),
('Paul Ortega','paul16@mail.com','pwd16hash','admin',NOW()),
('Janine Perez','janine17@mail.com','pwd17hash','admin',NOW()),
('Carlo Bautista','carlo18@mail.com','pwd18hash','admin',NOW()),
('Sofia Velasco','sofia19@mail.com','pwd19hash','admin',NOW()),
('Ivan Navarro','ivan20@mail.com','pwd20hash','admin',NOW());

INSERT INTO Room (number, type, description, price_per_nigth, status, created_at) VALUES
('101','Single','Single bed','700','available',NOW()),
('102','Single','Single bed','700','available',NOW()),
('103','Single','Single bed','700','available',NOW()),
('104','Single','Single bed','700','available',NOW()),
('105','Single','Single bed','700','available',NOW()),
('201','Double','Double bed','1500','available',NOW()),
('202','Double','Double bed','1500','available',NOW()),
('203','Double','Double bed','1500','available',NOW()),
('204','Double','Double bed','1500','available',NOW()),
('205','Double','Double bed','1500','available',NOW()),
('301','Suite','Luxury suite','3000','available',NOW()),
('302','Suite','Luxury suite','3000','available',NOW()),
('303','Suite','Luxury suite','3000','available',NOW()),
('304','Suite','Luxury suite','3000','available',NOW()),
('305','Suite','Luxury suite','3000','available',NOW()),
('401','Single','Single bed','700','maintenance',NOW()),
('402','Double','Double bed','1500','maintenance',NOW()),
('403','Suite','Luxury suite','3000','maintenance',NOW()),
('404','Single','Single bed','700','maintenance',NOW()),
('405','Double','Double bed','1500','maintenance',NOW());

INSERT INTO InventoryItem (name, quantity, room_id, created_at) VALUES
('towel',5,1,NOW()),
('bedsheets',2,1,NOW()),
('soap',4,1,NOW()),
('shampoo',3,2,NOW()),
('toilet paper',6,2,NOW()),
('keycards',2,2,NOW()),
('towel',5,3,NOW()),
('bedsheets',2,3,NOW()),
('soap',4,4,NOW()),
('shampoo',3,4,NOW()),
('toilet paper',6,5,NOW()),
('keycards',2,5,NOW()),
('towel',5,6,NOW()),
('bedsheets',2,6,NOW()),
('soap',4,7,NOW()),
('shampoo',3,7,NOW()),
('toilet paper',6,8,NOW()),
('keycards',2,8,NOW()),
('towel',5,9,NOW()),
('bedsheets',2,10,NOW());

INSERT INTO Reservation (user_id, room_id, check_in, check_out, total_amount, status, created_at) VALUES
(1,1,'2025-12-20','2025-12-22',1400,'booked',NOW()),
(2,2,'2025-12-21','2025-12-23',1400,'booked',NOW()),
(3,3,'2025-12-22','2025-12-24',1400,'booked',NOW()),
(4,4,'2025-12-23','2025-12-25',1400,'booked',NOW()),
(5,5,'2025-12-24','2025-12-26',1400,'booked',NOW()),
(6,6,'2025-12-20','2025-12-22',3000,'booked',NOW()),
(7,7,'2025-12-21','2025-12-23',3000,'booked',NOW()),
(8,8,'2025-12-22','2025-12-24',3000,'booked',NOW()),
(9,9,'2025-12-23','2025-12-25',3000,'booked',NOW()),
(10,10,'2025-12-24','2025-12-26',3000,'booked',NOW()),
(11,11,'2025-12-20','2025-12-22',6000,'booked',NOW()),
(12,12,'2025-12-21','2025-12-23',6000,'booked',NOW()),
(13,13,'2025-12-22','2025-12-24',6000,'booked',NOW()),
(14,14,'2025-12-23','2025-12-25',6000,'booked',NOW()),
(15,15,'2025-12-24','2025-12-26',6000,'booked',NOW()),
(16,16,'2025-12-20','2025-12-22',1400,'completed',NOW()),
(17,17,'2025-12-21','2025-12-23',1400,'completed',NOW()),
(18,18,'2025-12-22','2025-12-24',3000,'completed',NOW()),
(19,19,'2025-12-23','2025-12-25',3000,'completed',NOW()),
(20,20,'2025-12-24','2025-12-26',6000,'completed',NOW());

INSERT INTO FeedBack (user_id, room_id, rating, comment, created_at) VALUES
(1,1,5,'Excellent stay',NOW()),
(2,2,4,'Good service',NOW()),
(3,3,5,'Very clean',NOW()),
(4,4,4,'Comfortable',NOW()),
(5,5,3,'Average',NOW()),
(6,6,5,'Luxury feel',NOW()),
(7,7,4,'Nice room',NOW()),
(8,8,5,'Highly recommended',NOW()),
(9,9,4,'Good value',NOW()),
(10,10,5,'Perfect',NOW()),
(11,11,5,'Amazing',NOW()),
(12,12,4,'Nice experience',NOW()),
(13,13,5,'Very good',NOW()),
(14,14,4,'Satisfied',NOW()),
(15,15,5,'Loved it',NOW()),
(16,16,3,'Okay stay',NOW()),
(17,17,4,'Comfortable',NOW()),
(18,18,5,'Excellent',NOW()),
(19,19,4,'Good',NOW()),
(20,20,5,'Fantastic',NOW());

INSERT INTO Notification (message, reserved_time, role_target, created_at) VALUES
('New reservation created',NOW(),'staff',NOW()),
('Room maintenance scheduled',NOW(),'staff',NOW()),
('Reservation completed',NOW(),'admin',NOW()),
('New feedback received',NOW(),'admin',NOW()),
('Low inventory alert',NOW(),'staff',NOW()),
('System update notice',NOW(),'admin',NOW()),
('New booking alert',NOW(),'staff',NOW()),
('Payment received',NOW(),'admin',NOW()),
('Room status updated',NOW(),'staff',NOW()),
('New user registered',NOW(),'admin',NOW()),
('Reservation cancelled',NOW(),'staff',NOW()),
('Inventory restocked',NOW(),'staff',NOW()),
('Monthly report ready',NOW(),'admin',NOW()),
('Feedback reminder',NOW(),'customer',NOW()),
('Booking confirmation',NOW(),'customer',NOW()),
('Checkout reminder',NOW(),'customer',NOW()),
('Maintenance completed',NOW(),'staff',NOW()),
('New promo available',NOW(),'customer',NOW()),
('Security update',NOW(),'admin',NOW()),
('System backup completed',NOW(),'admin',NOW());


