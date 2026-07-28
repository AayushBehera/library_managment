package com.searchengine.controller;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.http.HttpStatus;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.*;
import org.springframework.web.reactive.function.client.WebClient;
import org.springframework.core.ParameterizedTypeReference;
import reactor.core.publisher.Mono;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;

@RestController
@RequestMapping("/ai")
public class AiProxyController {

    private static final Logger log = LoggerFactory.getLogger(AiProxyController.class);

    private final WebClient aiProviderClient;
    private final String aiProvider;
    private final String aiProviderApiKey;
    private final String aiProviderModel;

    public AiProxyController(
            @Value("${ai.provider:gemini}") String aiProvider,
            @Value("${ai.api-key:}") String aiApiKey,
            @Value("${ai.base-url:}") String aiBaseUrl,
            @Value("${ai.model:gemini-2.0-flash}") String aiModel) {
        this.aiProvider = aiProvider.toLowerCase();
        this.aiProviderApiKey = aiApiKey;
        this.aiProviderModel = aiModel;

        String baseUrl = resolveBaseUrl(aiBaseUrl);

        WebClient.Builder clientBuilder = WebClient.builder()
            .baseUrl(baseUrl)
            .defaultHeader("Content-Type", "application/json");

        if (!"gemini".equals(this.aiProvider) && aiApiKey != null && !aiApiKey.isBlank()) {
            clientBuilder.defaultHeader("Authorization", "Bearer " + aiApiKey);
        }

        this.aiProviderClient = clientBuilder.build();
    }

    private String resolveBaseUrl(String baseUrl) {
        if (baseUrl != null && !baseUrl.isBlank()) {
            return baseUrl;
        }
        return switch (aiProvider) {
            case "gemini" -> "https://generativelanguage.googleapis.com/v1beta";
            case "openrouter" -> "https://openrouter.ai/api/v1";
            case "groq" -> "https://api.groq.com/openai/v1";
            default -> throw new IllegalArgumentException("Unsupported AI provider: " + aiProvider);
        };
    }

    @PostMapping("/chat")
    public Mono<ResponseEntity<Map<String, Object>>> chat(@RequestBody Map<String, Object> request) {
        return aiProviderClient.post()
            .uri(resolveUri())
            .bodyValue(buildRequestBody(request))
            .retrieve()
            .bodyToMono(new ParameterizedTypeReference<Map<String, Object>>() {})
            .map(ResponseEntity::ok)
            .onErrorResume(e -> {
                log.error("AI provider request failed: {}", e.getMessage());
                return Mono.just(ResponseEntity.status(HttpStatus.BAD_GATEWAY)
                    .body(Map.of("error", "AI provider request failed")));
            });
    }

    @PostMapping("/summarize")
    public Mono<ResponseEntity<Map<String, Object>>> summarize(@RequestBody Map<String, Object> request) {
        return aiProviderClient.post()
            .uri(resolveUri())
            .bodyValue(buildRequestBody(request))
            .retrieve()
            .bodyToMono(new ParameterizedTypeReference<Map<String, Object>>() {})
            .map(response -> {
                String content = extractContent(response);
                return ResponseEntity.ok(Map.of("summary", content));
            })
            .onErrorResume(e -> {
                log.error("AI summarize request failed: {}", e.getMessage());
                return Mono.just(ResponseEntity.status(HttpStatus.BAD_GATEWAY)
                    .body(Map.of("error", "AI summarize request failed")));
            });
    }

    private String resolveUri() {
        return switch (aiProvider) {
            case "gemini" -> "/models/" + aiProviderModel.replace(".", "/") + ":generateContent?key=" + aiProviderApiKey;
            case "openrouter", "groq" -> "/chat/completions";
            default -> "/chat/completions";
        };
    }

    private Map<String, Object> buildRequestBody(Map<String, Object> request) {
        List<?> messages = (List<?>) request.getOrDefault("messages", List.of());
        double temperature = request.containsKey("temperature")
            ? ((Number) request.get("temperature")).doubleValue()
            : 0.7;
        int maxTokens = request.containsKey("max_tokens")
            ? ((Number) request.get("max_tokens")).intValue()
            : 2048;

        if ("gemini".equals(aiProvider)) {
            List<Map<String, Object>> contents = new ArrayList<>();
            for (Object msgObj : messages) {
                if (msgObj instanceof Map) {
                    Map<String, Object> msg = (Map<String, Object>) msgObj;
                    String role = msg.getOrDefault("role", "user");
                    Object content = msg.get("content");
                    String text = content instanceof String ? (String) content : content.toString();
                    contents.add(Map.of(
                        "role", role,
                        "parts", List.of(Map.of("text", text))
                    ));
                }
            }
            return Map.of(
                "contents", contents,
                "generationConfig", Map.of(
                    "temperature", temperature,
                    "maxOutputTokens", maxTokens
                )
            );
        }
        return Map.of(
            "model", aiProviderModel,
            "messages", messages,
            "temperature", temperature,
            "max_tokens", maxTokens
        );
    }

    @SuppressWarnings("unchecked")
    private String extractContent(Map<String, Object> response) {
        if ("gemini".equals(aiProvider)) {
            try {
                List<Map<String, Object>> candidates = (List<Map<String, Object>>) response.get("candidates");
                if (candidates != null && !candidates.isEmpty()) {
                    Map<String, Object> content = (Map<String, Object>) candidates.get(0).get("content");
                    List<Map<String, Object>> parts = (List<Map<String, Object>>) content.get("parts");
                    if (parts != null && !parts.isEmpty()) {
                        return (String) parts.get(0).get("text");
                    }
                }
            } catch (Exception e) {
                log.warn("Failed to extract Gemini response content: {}", e.getMessage());
            }
        } else {
            try {
                List<Map<String, Object>> choices = (List<Map<String, Object>>) response.get("choices");
                if (choices != null && !choices.isEmpty()) {
                    Map<String, Object> message = (Map<String, Object>) choices.get(0).get("message");
                    return (String) message.get("content");
                }
            } catch (Exception e) {
                log.warn("Failed to extract AI response content: {}", e.getMessage());
            }
        }
        return "";
    }
}