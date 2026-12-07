FROM node:20-alpine

WORKDIR /app

COPY package.json ./
COPY node_modules/ ./node_modules/

COPY app.js .
COPY review.js .
COPY dealership.js .
COPY inventory.js .
COPY data/ ./data/

RUN ln -s data/reviews.json reviews.json \
    && ln -s data/dealerships.json dealerships.json

EXPOSE 3030

CMD ["node", "app.js"]
