package com.churn.prediction.domain.usecase

import com.churn.prediction.domain.model.ChurnPrediction
import com.churn.prediction.domain.model.CustomerData
import com.churn.prediction.domain.repository.ChurnRepository
import javax.inject.Inject

class PredictChurnUseCase @Inject constructor(
    private val repository: ChurnRepository,
) {
    suspend operator fun invoke(customerData: CustomerData): Result<ChurnPrediction> {
        return runCatching { repository.predictChurn(customerData) }
    }
}
