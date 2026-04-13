package com.churn.prediction.data.remote

import com.churn.prediction.data.remote.dto.ChurnRequestDto
import com.churn.prediction.data.remote.dto.ChurnResponseDto
import retrofit2.http.Body
import retrofit2.http.GET
import retrofit2.http.POST

interface ChurnApi {

    @POST("predict-churn")
    suspend fun predictChurn(@Body request: ChurnRequestDto): ChurnResponseDto

    @GET("health")
    suspend fun health(): Map<String, String>
}
