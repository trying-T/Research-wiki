package com.example.ai4research.core.network

import com.example.ai4research.BuildConfig
import okhttp3.Interceptor
import okhttp3.Response

class IngestAuthInterceptor : Interceptor {
    override fun intercept(chain: Interceptor.Chain): Response {
        val token = BuildConfig.AI4RESEARCH_INGEST_TOKEN.trim()
        val requestBuilder = chain.request().newBuilder()
        if (token.isNotEmpty()) {
            requestBuilder.header("Authorization", "Bearer $token")
        }
        return chain.proceed(requestBuilder.build())
    }
}
