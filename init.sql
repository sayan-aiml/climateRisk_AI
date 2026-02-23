-- Create PostGIS extension
CREATE EXTENSION IF NOT EXISTS postgis;
CREATE EXTENSION IF NOT EXISTS postgis_topology;

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_locations_geometry ON locations USING GIST (geometry);
CREATE INDEX IF NOT EXISTS idx_locations_city ON locations (city);
CREATE INDEX IF NOT EXISTS idx_locations_state ON locations (state);
CREATE INDEX IF NOT EXISTS idx_flood_assessments_location ON flood_risk_assessments (location_id);
CREATE INDEX IF NOT EXISTS idx_flood_assessments_date ON flood_risk_assessments (assessment_date);
CREATE INDEX IF NOT EXISTS idx_heat_assessments_location ON heat_risk_assessments (location_id);
CREATE INDEX IF NOT EXISTS idx_cvi_location ON climate_vulnerability_indices (location_id);

-- Create sample data for testing (Bangalore locations)
INSERT INTO locations (id, name, city, state, country, latitude, longitude, geometry) VALUES
('123e4567-e89b-12d3-a456-426614174000', 'Bangalore Palace Area', 'Bangalore', 'Karnataka', 'India', 12.9983, 77.5946, ST_SetSRID(ST_Point(77.5946, 12.9983), 4326)),
('123e4567-e89b-12d3-a456-426614174001', 'MG Road', 'Bangalore', 'Karnataka', 'India', 12.9762, 77.5946, ST_SetSRID(ST_Point(77.5946, 12.9762), 4326)),
('123e4567-e89b-12d3-a456-426614174002', 'Electronic City', 'Bangalore', 'Karnataka', 'India', 12.8391, 77.6776, ST_SetSRID(ST_Point(77.6776, 12.8391), 4326)),
('123e4567-e89b-12d3-a456-426614174003', 'Whitefield', 'Bangalore', 'Karnataka', 'India', 12.9719, 77.7499, ST_SetSRID(ST_Point(77.7499, 12.9719), 4326)),
('123e4567-e89b-12d3-a456-426614174004', 'Koramangala', 'Bangalore', 'Karnataka', 'India', 12.9352, 77.6245, ST_SetSRID(ST_Point(77.6245, 12.9352), 4326))
ON CONFLICT DO NOTHING;

-- Create a sample admin user
INSERT INTO users (id, email, hashed_password, first_name, last_name, company, role, is_active, is_verified) VALUES
('123e4567-e89b-12d3-a456-426614174005', 'admin@climaterisk.ai', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj/RK.PZvO.S', 'Admin', 'User', 'ClimateRisk AI', 'admin', true, true)
ON CONFLICT DO NOTHING;

-- Sample flood risk assessments
INSERT INTO flood_risk_assessments (id, location_id, assessment_date, risk_score, risk_level, rainfall_intensity, drainage_efficiency, terrain_slope, soil_permeability, land_use_type, elevation_difference, confidence_score, model_version) VALUES
('123e4567-e89b-12d3-a456-426614174006', '123e4567-e89b-12d3-a456-426614174000', NOW(), 0.75, 'high', 25.0, 0.4, 1.2, 1.5, 'residential', 0.8, 0.85, '1.0.0'),
('123e4567-e89b-12d3-a456-426614174007', '123e4567-e89b-12d3-a456-426614174001', NOW(), 0.45, 'medium', 18.0, 0.6, 0.8, 2.0, 'commercial', 1.2, 0.82, '1.0.0'),
('123e4567-e89b-12d3-a456-426614174008', '123e4567-e89b-12d3-a456-426614174002', NOW(), 0.25, 'low', 12.0, 0.8, 2.1, 3.5, 'industrial', 2.5, 0.88, '1.0.0'),
('123e4567-e89b-12d3-a456-426614174009', '123e4567-e89b-12d3-a456-426614174003', NOW(), 0.65, 'high', 22.0, 0.5, 1.8, 1.2, 'residential', 1.1, 0.80, '1.0.0'),
('123e4567-e89b-12d3-a456-426614174010', '123e4567-e89b-12d3-a456-426614174004', NOW(), 0.55, 'medium', 20.0, 0.65, 1.5, 1.8, 'mixed', 0.9, 0.84, '1.0.0')
ON CONFLICT DO NOTHING;

-- Sample heat risk assessments
INSERT INTO heat_risk_assessments (id, location_id, assessment_date, surface_temp_day, surface_temp_night, air_temp_day, air_temp_night, green_cover_percent, building_density, pavement_area, water_bodies, heat_risk_score, heat_risk_level, heat_island_intensity, confidence_score, model_version) VALUES
('123e4567-e89b-12d3-a456-426614174011', '123e4567-e89b-12d3-a456-426614174000', NOW(), 38.5, 28.2, 35.1, 26.8, 25.0, 75.0, 60.0, 5.0, 0.72, 'high', 3.2, 0.85, '1.0.0'),
('123e4567-e89b-12d3-a456-426614174012', '123e4567-e89b-12d3-a456-426614174001', NOW(), 41.2, 30.1, 37.8, 28.5, 15.0, 85.0, 75.0, 2.0, 0.85, 'critical', 5.1, 0.88, '1.0.0'),
('123e4567-e89b-12d3-a456-426614174013', '123e4567-e89b-12d3-a456-426614174002', NOW(), 36.8, 27.5, 33.2, 25.9, 35.0, 60.0, 45.0, 8.0, 0.58, 'medium', 2.1, 0.82, '1.0.0'),
('123e4567-e89b-12d3-a456-426614174014', '123e4567-e89b-12d3-a456-426614174003', NOW(), 39.1, 28.8, 35.7, 27.2, 20.0, 70.0, 65.0, 3.0, 0.78, 'high', 3.8, 0.86, '1.0.0'),
('123e4567-e89b-12d3-a456-426614174015', '123e4567-e89b-12d3-a456-426614174004', NOW(), 37.3, 28.0, 34.1, 26.5, 30.0, 65.0, 55.0, 6.0, 0.65, 'high', 2.8, 0.83, '1.0.0')
ON CONFLICT DO NOTHING;