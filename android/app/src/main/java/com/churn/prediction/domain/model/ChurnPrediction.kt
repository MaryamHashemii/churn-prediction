package com.churn.prediction.domain.model

data class ChurnPrediction(
    val willChurn: Boolean,
    val probability: Double,
)
