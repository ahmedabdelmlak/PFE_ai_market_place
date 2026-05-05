# How to Rebuild and Restart Docker Containers

This guide explains the common commands used to rebuild and restart the Docker containers in this project. Use these commands whenever you make changes to the source code, environment variables, or Dockerfiles.

## 1. Rebuild and Restart Everything

If you want to rebuild all the services defined in your `docker-compose.yml` and restart them in the background:

```bash
# 1. Build the images
docker compose build

# 2. Start the containers in detached mode (background)
docker compose up -d
```

*Note: You can combine them into a single step if preferred: `docker compose up -d --build`*

## 2. Rebuild and Restart a Specific Service

If you only made changes to a specific service (like the `backend` or `frontend`), you can scope the build and restart commands to just that service to save time.

### Backend

```bash
# Rebuild the backend image
docker compose build backend

# Restart the backend container
docker compose up -d backend
```

### Frontend

```bash
# Rebuild the frontend image
docker compose build frontend

# Restart the frontend container
docker compose up -d frontend
```

## 3. Stopping Containers

To completely stop and remove all running containers, networks, and default volumes created by `docker compose up`:

```bash
docker compose down
```

**Warning:** If you want to also remove named volumes (which will delete your database data and saved files), append the `-v` flag:

```bash
docker compose down -v
```

## 4. Viewing Logs

To see what's happening inside the containers and catch any errors, you can stream the logs:

```bash
# View logs for all services
docker compose logs -f

# View logs for a specific service (e.g., backend)
docker compose logs -f backend
```

## 5. Cleaning Up (Optional)

If you have heavily modified Dockerfiles and want to ensure Docker isn't using an old cache, you can force a clean build:

```bash
docker compose build --no-cache
```

To remove unused data, dangling images, and free up disk space:

```bash
docker system prune -f
```
