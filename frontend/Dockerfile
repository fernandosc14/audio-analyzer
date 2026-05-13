# Frontend Dockerfile for Next.js app
FROM node:20-bullseye-slim

ENV NEXT_TELEMETRY_DISABLED=1
ARG NEXT_PUBLIC_API_URL=http://localhost:8000
ENV NEXT_PUBLIC_API_URL=$NEXT_PUBLIC_API_URL

WORKDIR /app

# Install build tools for native modules
RUN apt-get update && apt-get install -y --no-install-recommends \
		build-essential python3 make g++ \
	&& rm -rf /var/lib/apt/lists/*

# Install dependencies
# When building with context `frontend/`, package.json is at the build context root
COPY package*.json ./
RUN npm ci --silent

# Copy sources and build
COPY . .
RUN npm run build

ENV NODE_ENV=production
EXPOSE 3000

# Start Next.js in production mode
CMD ["npm", "run", "start"]
