package com.churn.prediction.domain.repository

import com.churn.prediction.domain.model.ChurnPrediction
import com.churn.prediction.domain.model.CustomerData

interface ChurnRepository {
    suspend fun predictChurn(customerData: CustomerData): ChurnPrediction
}
