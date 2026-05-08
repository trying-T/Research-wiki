package com.example.ai4research.data.repository

import com.example.ai4research.BuildConfig
import com.example.ai4research.data.remote.api.IngestApiService
import com.example.ai4research.data.remote.dto.IngestRequestDto
import com.example.ai4research.domain.model.ItemType
import com.example.ai4research.domain.model.ResearchItem
import retrofit2.HttpException
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale
import java.util.TimeZone
import javax.inject.Inject
import javax.inject.Singleton
import kotlinx.serialization.json.Json
import kotlinx.serialization.json.JsonElement

data class WikiSyncResult(
    val jobId: String,
    val status: String,
    val project: String,
    val rawFile: String?,
    val markdownTargets: List<String>,
    val githubReadmeFetched: Boolean,
    val githubReadmeError: String? = null
)

@Singleton
class CloudIngestRepository @Inject constructor(
    private val ingestApiService: IngestApiService
) {
    private val isoFormat = SimpleDateFormat("yyyy-MM-dd'T'HH:mm:ss'Z'", Locale.US).apply {
        timeZone = TimeZone.getTimeZone("UTC")
    }

    suspend fun syncItemToWiki(item: ResearchItem): Result<WikiSyncResult> {
        if (BuildConfig.AI4RESEARCH_INGEST_TOKEN.trim().isEmpty()) {
            return Result.failure(
                IllegalStateException(
                    "Ingest token is missing. Set AI4RESEARCH_INGEST_TOKEN in .env.local."
                )
            )
        }

        return runCatching {
            val ingestResponse = ingestApiService.ingest(item.toIngestRequest())
            val jobResponse = runCatching { ingestApiService.getJob(ingestResponse.jobId) }.getOrNull()
            WikiSyncResult(
                jobId = jobResponse?.jobId ?: ingestResponse.jobId,
                status = jobResponse?.status ?: ingestResponse.status,
                project = jobResponse?.project ?: ingestResponse.project,
                rawFile = jobResponse?.rawFile ?: ingestResponse.rawFile,
                markdownTargets = jobResponse?.markdownTargets ?: ingestResponse.markdownTargets,
                githubReadmeFetched = jobResponse?.githubReadme?.fetched == true,
                githubReadmeError = jobResponse?.githubReadme?.error ?: jobResponse?.error ?: ingestResponse.error
            )
        }.recoverCatching { throwable ->
            throw Exception(throwable.readableMessage(), throwable)
        }
    }

    private fun ResearchItem.toIngestRequest(): IngestRequestDto {
        val triggeredAt = isoFormat.format(Date())
        return IngestRequestDto(
            itemId = id,
            title = title.ifBlank { "Untitled Item" },
            sourceType = resolveSourceType(this),
            itemType = type.toServerString(),
            project = projectName?.takeIf { it.isNotBlank() } ?: projectId ?: "unassigned",
            summary = summary,
            contentMarkdown = contentMarkdown.ifBlank { summary },
            note = note,
            sourceUrl = originUrl,
            audioUrl = audioUrl,
            metaJson = parseMetaJson(rawMetaJson),
            createdAt = isoFormat.format(createdAt),
            triggeredAt = triggeredAt
        )
    }

    private fun resolveSourceType(item: ResearchItem): String {
        val sourceUrl = item.originUrl.orEmpty().lowercase()
        if ("github.com/" in sourceUrl) {
            return "github"
        }
        return when (item.type) {
            ItemType.INSIGHT -> "insight"
            ItemType.PAPER -> "paper"
            ItemType.ARTICLE -> "article"
            ItemType.COMPETITION -> "competition"
            ItemType.VOICE -> "voice"
        }
    }

    private fun parseMetaJson(rawMetaJson: String?): JsonElement? {
        if (rawMetaJson.isNullOrBlank()) return null
        return runCatching { Json.parseToJsonElement(rawMetaJson) }.getOrNull()
    }

    private fun Throwable.readableMessage(): String {
        return when (this) {
            is HttpException -> {
                val errorBody = runCatching { response()?.errorBody()?.string() }
                    .getOrNull()
                    ?.takeIf { it.isNotBlank() }
                "HTTP ${code()}${errorBody?.let { ": $it" } ?: ""}"
            }

            else -> message ?: javaClass.simpleName
        }
    }
}
