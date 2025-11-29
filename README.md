# Food Facilities Challenge


This is a project I created to solve a coding challenge. The project is written in Python 3.11 and powered by FastAPI which will facilitate performance and API documentation. The data will be stored using PostgreSQL, allowing easy table updates.  

The project is a backend for an app that will help users find food trucks in SF by name, street name or geographic location.

## Documentation
View the interactive API documentation once the server is running:
- **Swagger UI**: [http://localhost:8080/docs](http://localhost:8080/docs)
- **ReDoc**: [http://localhost:8080/redoc](http://localhost:8080/redoc)

## Frontend
A barebones frontend site is hosted at [http://localhost:8080/](http://localhost:8080/). Currently there is no styling, just an example site.

## Endpoints
### ```/search/name```
Search for food trucks by name.  If no status is provided, trucks of any status will be returned.

For faster search and better UX, the function queries the DB for exact match before going to substring match

### ```/search/street```
Search for food trucks on a given street. If no status is provided, trucks of any status will be returned.

Since substring match is requested in the feature, search goes straight to substring match and returns the info queried from the DB

### ```/search/location```
Search for the five nearest food trucks by latitude and longitude using actual travel distance powered by OSRM. Only returns trucks that are currently approved if no status is provided.

API returns the 5 nearest food trucks, sorted by distance. However the user won't care about the true distance, only about the distance they have to take. The API casts a wide net retrieving the 20 closest trucks and then uses the OSRM API to calculate the estimated route distance, returning 5 trucks that have the shortest travel distance for the user, ranked by distance from low to high.

## Prerequisites
- Python 3.11
- Docker (tested on Docker v29.0.1)

## Installation

### Setup the docker image:
```bash
docker compose up --build
```
Database should automatically populate

### Add SFGov API key to .env (SODA3)
API script will fall back to SODA2. For best performance, register and add an authentication key to access SFGov API

## Features
- **Smart Location Search**: Uses OSRM routing API to calculate real-world driving distances instead of straight-line distance, ensuring users find the most accessible food trucks
- **Full Docker Containerization**: Complete Docker Compose setup with PostgreSQL, health checks, and hot-reload for development
- **Interactive API Documentation**: Auto-generated Swagger UI and ReDoc interfaces for easy API exploration
- **Multiple Data Sources**: Import data via CSV file or directly from SF Gov API (SODA2/SODA3)
- **Case-Insensitive Search**: All text searches ignore case for better user experience
- **Input Validation**: Query parameter validation with FastAPI to ensure data integrity
- **Health Check Endpoint**: `/health` endpoint for monitoring and orchestration

## Testing 
To run unit tests on this project, run ```pytest tests```.

## Tasks
- Add logging and dashboard
- location endpoint initial filtering uses pythagorean distance that does not account for the earth's curvature
- Use OSRM locally (it is open source) instead of relying on the API
- Implement a testing environment and DB for black box testing
- Add auth token to SFGov SODA3 API request
- Handle migration between SODA2 and SODA3

