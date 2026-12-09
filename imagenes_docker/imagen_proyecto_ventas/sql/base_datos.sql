SET NAMES utf8mb4;
-- Esquema de la base de datos del panel de ventas
CREATE DATABASE IF NOT EXISTS tienda CHARACTER SET utf8mb4;
USE tienda;

DROP TABLE IF EXISTS detalle_ventas;
DROP TABLE IF EXISTS ventas;
DROP TABLE IF EXISTS clientes;
DROP TABLE IF EXISTS productos;

CREATE TABLE productos (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    categoria VARCHAR(50) NOT NULL,
    tipo ENUM('fisico', 'digital') NOT NULL,
    precio DECIMAL(10,2) NOT NULL,
    coste DECIMAL(10,2) NOT NULL,
    stock INT NULL,              -- solo físicos
    peso_kg DECIMAL(6,2) NULL,   -- solo físicos
    tamano_mb INT NULL,          -- solo digitales
    licencia VARCHAR(30) NULL    -- solo digitales
);

CREATE TABLE clientes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nombre VARCHAR(100) NOT NULL,
    email VARCHAR(120) NOT NULL UNIQUE,
    ciudad VARCHAR(60) NOT NULL,
    fecha_alta DATE NOT NULL
);

CREATE TABLE ventas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    cliente_id INT NOT NULL,
    fecha DATETIME NOT NULL,
    FOREIGN KEY (cliente_id) REFERENCES clientes(id)
);

CREATE TABLE detalle_ventas (
    id INT AUTO_INCREMENT PRIMARY KEY,
    venta_id INT NOT NULL,
    producto_id INT NOT NULL,
    cantidad INT NOT NULL,
    precio_unitario DECIMAL(10,2) NOT NULL,
    FOREIGN KEY (venta_id) REFERENCES ventas(id),
    FOREIGN KEY (producto_id) REFERENCES productos(id)
);

CREATE INDEX idx_ventas_fecha ON ventas(fecha);
CREATE INDEX idx_detalle_producto ON detalle_ventas(producto_id);

-- Datos base (catálogo y clientes)
INSERT INTO productos (nombre, categoria, tipo, precio, coste, stock, peso_kg, tamano_mb, licencia) VALUES
('Teclado mecánico', 'Periféricos', 'fisico', 89.9, 52.0, 120, 0.95, NULL, NULL),
('Ratón inalámbrico', 'Periféricos', 'fisico', 34.5, 18.0, 200, 0.12, NULL, NULL),
('Monitor 27 pulgadas', 'Pantallas', 'fisico', 249.0, 170.0, 40, 5.8, NULL, NULL),
('Webcam HD', 'Pantallas', 'fisico', 59.0, 31.0, 90, 0.2, NULL, NULL),
('Curso de Python', 'Formación', 'digital', 49.0, 5.0, NULL, NULL, 1800, 'personal'),
('Curso de SQL', 'Formación', 'digital', 39.0, 4.0, NULL, NULL, 1200, 'personal'),
('Pack de iconos', 'Recursos', 'digital', 15.0, 1.0, NULL, NULL, 250, 'comercial'),
('Plantillas de dashboard', 'Recursos', 'digital', 29.0, 2.0, NULL, NULL, 90, 'comercial'),
('E-book de pandas', 'Formación', 'digital', 19.9, 1.5, NULL, NULL, 35, 'personal');

INSERT INTO clientes (nombre, email, ciudad, fecha_alta) VALUES
('Lucía Martín', 'lucia.martin0@example.com', 'Madrid', '2025-08-12'),
('Carlos Gómez', 'carlos.gomez1@example.com', 'Zaragoza', '2026-06-23'),
('Marta Ruiz', 'marta.ruiz2@example.com', 'Barcelona', '2026-02-15'),
('Javier Torres', 'javier.torres3@example.com', 'Barcelona', '2026-03-13'),
('Elena Navarro', 'elena.navarro4@example.com', 'Madrid', '2025-06-23'),
('Pablo Díaz', 'pablo.diaz5@example.com', 'Zaragoza', '2025-07-24'),
('Laura Sanz', 'laura.sanz6@example.com', 'Madrid', '2025-09-29'),
('Andrés Molina', 'andres.molina7@example.com', 'Sevilla', '2025-09-06'),
('Sara Ortega', 'sara.ortega8@example.com', 'Madrid', '2026-06-19'),
('Diego Romero', 'diego.romero9@example.com', 'Barcelona', '2026-05-19'),
('Paula Castro', 'paula.castro10@example.com', 'Bilbao', '2026-03-08'),
('Álvaro Herrera', 'alvaro.herrera11@example.com', 'Madrid', '2025-08-31'),
('Irene Vega', 'irene.vega12@example.com', 'Barcelona', '2025-09-21'),
('Sergio Ramos', 'sergio.ramos13@example.com', 'Zaragoza', '2025-07-04'),
('Natalia Gil', 'natalia.gil14@example.com', 'Bilbao', '2025-07-11'),
('Raúl Serrano', 'raul.serrano15@example.com', 'Barcelona', '2025-12-03'),
('Carmen Blanco', 'carmen.blanco16@example.com', 'Bilbao', '2025-11-18'),
('Adrián Prieto', 'adrian.prieto17@example.com', 'Málaga', '2026-02-13'),
('Beatriz Cano', 'beatriz.cano18@example.com', 'Málaga', '2026-07-02'),
('Hugo Marín', 'hugo.marin19@example.com', 'Zaragoza', '2026-04-15');
