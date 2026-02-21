FROM node:20-alpine

WORKDIR /app

ARG VITE_API_BASE_URL=http://localhost:8000
ENV VITE_API_BASE_URL=$VITE_API_BASE_URL

COPY package.json /app/package.json

RUN npm install

COPY . /app

EXPOSE 5173

CMD ["npm", "run", "dev"]
