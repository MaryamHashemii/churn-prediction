package com.churn.prediction.data.repository

import com.churn.prediction.data.mapper.toDomain
import com.churn.prediction.data.mapper.toDto
import com.churn.prediction.data.remote.ChurnApi
import com.churn.prediction.domain.model.ChurnPrediction
import com.churn.prediction.domain.model.CustomerData
import com.churn.prediction.domain.repository.ChurnRepository
import javax.inject.Inject

class ChurnRepositoryImpl @Inject constructor(
    private val api: ChurnApi,
) : ChurnRepository {

    override suspend fun predictChurn(customerData: CustomerData): ChurnPrediction {
        return api.predictChurn(customerData.toDto()).toDomain()
    }
}
