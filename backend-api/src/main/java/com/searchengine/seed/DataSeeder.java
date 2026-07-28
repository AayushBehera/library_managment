package com.searchengine.seed;

import com.searchengine.entity.DocumentAuthorEntity;
import com.searchengine.entity.DocumentEntity;
import com.searchengine.entity.DocumentTagEntity;
import com.searchengine.repository.DocumentRepository;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.boot.CommandLineRunner;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.transaction.annotation.Transactional;

import java.time.Instant;
import java.time.temporal.ChronoUnit;
import java.util.*;

@Configuration
public class DataSeeder {

    private static final Logger log = LoggerFactory.getLogger(DataSeeder.class);

    private static final String[][] GENRES = {
        {"Classic Literature", "classic-literature"},
        {"Modern Fiction", "modern-fiction"},
        {"Science & Research", "science"},
        {"Technology & Programming", "computer-science"},
        {"History & Biography", "history"},
        {"Philosophy & Psychology", "philosophy"},
        {"Business & Economics", "business"},
        {"Arts & Humanities", "arts"},
        {"Medicine & Health", "medicine"},
        {"Social Sciences", "social-sciences"},
        {"Young Adult & Children", "young-adult"},
        {"Reference & Education", "education"},
    };

    private static final String[][] AUTHORS_BY_GENRE = {
        {"Jane Austen", "Charles Dickens", "Emily Bronte", "Charlotte Bronte", "Thomas Hardy"},
        {"Stephen King", "J.K. Rowling", "George R.R. Martin", "J.R.R. Tolkien", "Agatha Christie"},
        {"Dr. Smith", "Dr. Johnson", "Dr. Williams", "Dr. Brown", "Dr. Jones"},
        {"Tech Author", "Dev Guide", "Code Master", "Stack Reference", "GitHub Press"},
        {"Prof. Anderson", "Prof. Baker", "Prof. Clark", "Prof. Davis", "Prof. Evans"},
        {"Scholar Alpha", "Scholar Beta", "Scholar Gamma", "Philosopher One", "Philosopher Two"},
        {"Business Guru", "Finance Expert", "Marketing Pro", "Strategy Lead", "Management Org"},
        {"Art Historian", "Music Scholar", "Film Critic", "Architecture Press", "Photo Journal"},
        {"Dr. Medical", "Physician Group", "Clinical Press", "Health Science", "Pharma Ref"},
        {"Academic Press", "Social Studies", "Anthro Journal", "Political Review", "Edu Publish"},
        {"Kids Author", "Story Press", "Adventure Books", "Fantasy World", "Learning Fun"},
        {"Encyclopedia Co", "Reference Press", "Handbook Group", "Manual Series", "Atlas Pub"},
    };

    @Bean
    @Transactional
    public CommandLineRunner seedDatabase(DocumentRepository documentRepository) {
        return args -> {
            if (documentRepository.count() > 0) {
                log.info("Database already seeded, skipping");
                return;
            }

            log.info("Seeding database with sample documents...");
            int totalBooks = 0;

            for (int genreIdx = 0; genreIdx < GENRES.length; genreIdx++) {
                String genreName = GENRES[genreIdx][0];
                String domain = GENRES[genreIdx][1];
                String[] authors = AUTHORS_BY_GENRE[genreIdx];

                int booksPerGenre = switch (genreIdx) {
                    case 0 -> 800;   // Classic Literature
                    case 1 -> 1200;  // Modern Fiction
                    case 2 -> 1500;  // Science
                    case 3 -> 1000;  // Technology
                    case 4 -> 1200;  // History
                    case 5 -> 800;   // Philosophy
                    case 6 -> 1000;  // Business
                    case 7 -> 1000;  // Arts
                    case 8 -> 800;   // Medicine
                    case 9 -> 800;   // Social Sciences
                    case 10 -> 500;  // Young Adult
                    case 11 -> 400;  // Reference
                    default -> 500;
                };

                List<DocumentEntity> batch = new ArrayList<>();

                for (int i = 0; i < booksPerGenre; i++) {
                    String docId = String.format("B%06d", totalBooks + 1);
                    String author = authors[i % authors.length];
                    int year = 1900 + new Random().nextInt(125);

                    DocumentEntity doc = new DocumentEntity();
                    doc.setId(docId);
                    doc.setTitle(String.format("%s - %s #%d", genreName, author, i + 1));
                    doc.setDocType("BOOK");
                    doc.setDomain(domain);
                    doc.setLanguage("en");
                    doc.setFileType("pdf");
                    doc.setSource("library-seed");
                    doc.setTrustScore(0.5 + new Random().nextDouble() * 0.4);
                    doc.setStatus("ACTIVE");
                    doc.setCreatedAt(Instant.now().minus(year * 365L, ChronoUnit.DAYS));
                    doc.setUpdatedAt(Instant.now());
                    doc.setPublishedAt(Instant.now().minus(year * 365L, ChronoUnit.DAYS));
                    doc.setAbstractText(String.format(
                        "A %s book by %s, published in %d. Part of the %s collection.",
                        genreName.toLowerCase(), author, year, genreName));

                    // Add author
                    DocumentAuthorEntity authorEntity = new DocumentAuthorEntity();
                    authorEntity.setDocument(doc);
                    authorEntity.setName(author);
                    doc.setAuthors(List.of(authorEntity));

                    // Add tags
                    DocumentTagEntity genreTag = new DocumentTagEntity();
                    genreTag.setDocument(doc);
                    genreTag.setKey("genre");
                    genreTag.setValue(genreName);

                    DocumentTagEntity yearTag = new DocumentTagEntity();
                    yearTag.setDocument(doc);
                    yearTag.setKey("year");
                    yearTag.setValue(String.valueOf(year));

                    doc.setTags(List.of(genreTag, yearTag));

                    batch.add(doc);

                    if (batch.size() >= 500) {
                        documentRepository.saveAll(batch);
                        documentRepository.flush();
                        batch.clear();
                    }

                    totalBooks++;
                }

                if (!batch.isEmpty()) {
                    documentRepository.saveAll(batch);
                    documentRepository.flush();
                }

                log.info("Seeded {} books for genre: {}", booksPerGenre, genreName);
            }

            log.info("Database seeding complete. Total documents: {}", totalBooks);
        };
    }
}
