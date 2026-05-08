package com.example.ai4research.data.remote.dto

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable
import kotlinx.serialization.json.JsonElement

@Serializable
data class IngestRequestDto(
    @SerialName("item_id")
    val itemId: String,
    @SerialName("title")
    val title: String,
    @SerialName("source_type")
    val sourceType: String,
    @SerialName("item_type")
    val itemType: String,
    @SerialName("project")
    val project: String? = null,
    @SerialName("summary")
    val summary: String = "",
    @SerialName("content_markdown")
    val contentMarkdown: String = "",
    @SerialName("note")
    val note: String? = null,
    @SerialName("source_url")
    val sourceUrl: String? = null,
    @SerialName("audio_url")
    val audioUrl: String? = null,
    @SerialName("meta_json")
    val metaJson: JsonElement? = null,
    @SerialName("created_at")
    val createdAt: String? = null,
    @SerialName("triggered_at")
    val triggeredAt: String
)

@Serializable
data class IngestAcceptedResponseDto(
    @SerialName("job_id")
    val jobId: String,
    @SerialName("status")
    val status: String,
    @SerialName("project")
    val project: String,
    @SerialName("markdown_targets")
    val markdownTargets: List<String> = emptyList(),
    @SerialName("raw_file")
    val rawFile: String? = null,
    @SerialName("error")
    val error: String? = null
)

@Serializable
data class GitHubReadmeDto(
    @SerialName("repo")
    val repo: String? = null,
    @SerialName("branch")
    val branch: String? = null,
    @SerialName("source_url")
    val sourceUrl: String? = null,
    @SerialName("readme_url")
    val readmeUrl: String? = null,
    @SerialName("excerpt")
    val excerpt: String? = null,
    @SerialName("fetched")
    val fetched: Boolean = false,
    @SerialName("error")
    val error: String? = null
)

@Serializable
data class IngestJobResponseDto(
    @SerialName("job_id")
    val jobId: String,
    @SerialName("status")
    val status: String,
    @SerialName("project")
    val project: String,
    @SerialName("markdown_targets")
    val markdownTargets: List<String> = emptyList(),
    @SerialName("raw_file")
    val rawFile: String? = null,
    @SerialName("github_readme")
    val githubReadme: GitHubReadmeDto? = null,
    @SerialName("error")
    val error: String? = null,
    @SerialName("updated_at")
    val updatedAt: String
)
