# Build context: repository root (needs ../proto)
FROM maven:3.9-eclipse-temurin-21 AS build
WORKDIR /app/backend-api
COPY backend-api/pom.xml ./
COPY proto /app/proto
RUN mvn dependency:go-offline -B
COPY backend-api/src ./src
RUN mvn clean package -DskipTests -B

FROM eclipse-temurin:21-jre-jammy
RUN apt-get update && apt-get install -y --no-install-recommends curl && rm -rf /var/lib/apt/lists/* \
    && useradd -r -u 1001 appuser
USER appuser
WORKDIR /app
COPY --from=build /app/backend-api/target/*.jar app.jar
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "app.jar"]
