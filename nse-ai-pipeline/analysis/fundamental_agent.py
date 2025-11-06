services:
  timescaledb:
    image: timescale/timescaledb:latest-pg14
    container_name: timescaledb
    environment:
      - POSTGRES_DB=stock_data
      - POSTGRES_USER=ts_user
      - POSTGRES_PASSWORD=ts_pass
    ports:
      - "5432:5432"
    volumes:
      - tsdata:/var/lib/postgresql/data

  mongo:
    image: mongo:6
    container_name: mongo
    ports:
      - "27017:27017"
    volumes:
      - mongodata:/data/db

  redis:
    image: redis:7
    container_name: redis
    ports:
      - "6379:6379"

  prefect:
    image: prefecthq/prefect:2-latest
    container_name: prefect
    ports:
      - "4200:4200"
    command: ["prefect", "orion", "start", "--host", "0.0.0.0"]

  app:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: nse_app
    env_file:
      - .env
    depends_on:
      - timescaledb
      - mongo
      - redis
      - prefect
    volumes:
      - ./app:/opt/app
    command: ["bash", "-c", "sleep 8 && python -u /opt/app/app/prefect_flow.py"]

volumes:
  tsdata:
  mongodata:
