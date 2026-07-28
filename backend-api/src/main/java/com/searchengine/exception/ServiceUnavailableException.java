package com.searchengine.exception;

public class ServiceUnavailableException extends RuntimeException {
    public ServiceUnavailableException(String message) {
        super(message);
    }

    public ServiceUnavailableException(String service, Exception cause) {
        super(service + " is unavailable: " + cause.getMessage(), cause);
    }
}
