package com.churn.prediction.data.remote.dto

import kotlinx.serialization.Serializable

@Serializable
data class ChurnResponseDto(
    val churn: Boolean,
    val probability: Double,
)
