package com.example.ai4research.data.remote.api

import com.example.ai4research.data.remote.dto.IngestAcceptedResponseDto
import com.example.ai4research.data.remote.dto.IngestJobResponseDto
import com.example.ai4research.data.remote.dto.IngestRequestDto
import retrofit2.http.Body
import retrofit2.http.GET
import retrofit2.http.POST
import retrofit2.http.Path

interface IngestApiService {
    @POST("api/v1/ingest")
    suspend fun ingest(@Body request: IngestRequestDto): IngestAcceptedResponseDto

    @GET("api/v1/jobs/{jobId}")
    suspend fun getJob(@Path("jobId") jobId: String): IngestJobResponseDto
}
